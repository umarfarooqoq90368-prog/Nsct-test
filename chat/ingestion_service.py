import os
import re
import logging
from typing import List, Dict, Any, Optional
from django.conf import settings
from django.db import transaction

from syllabus.models import Topic, Subtopic, SyllabusSectionI, SyllabusSectionII
from subjects.models import Subject
from .vector_db import VectorDatabase

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# Syllabus Document Ingestion
# ──────────────────────────────────────────────────────────────────

class SyllabusIngestionService:
    """Service for extracting, cleaning, and chunking syllabus document content."""
    
    # Minimum chunk size and overlap for good retrieval
    MIN_CHUNK_SIZE = 200
    MAX_CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 100
    
    @staticmethod
    def extract_text_from_pdf(pdf_path: str) -> str:
        """Extract text content from a PDF file."""
        try:
            import PyPDF2
            text = ""
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    text += page.extract_text() or ""
            return text
        except ImportError:
            logger.warning("PyPDF2 not installed - PDF extraction unavailable")
            return ""
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            return ""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text content."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep newlines and basic punctuation
        text = re.sub(r'[^\x00-\x7f]', '', text)  # Remove non-ASCII
        # Normalize multiple newlines
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = MAX_CHUNK_SIZE, 
                   overlap: int = CHUNK_OVERLAP) -> List[Dict[str, Any]]:
        """Split text into overlapping chunks for embedding."""
        chunks = []
        if not text or len(text) < chunk_size:
            if text:
                chunks.append({
                    "text": text,
                    "chunk_index": 0,
                    "title": "Full Document",
                })
            return chunks
        
        start = 0
        chunk_index = 0
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            # Try to break at a sentence boundary near the end
            if end < len(text):
                # Look for sentence endings (. ! ?) within last 100 chars
                search_start = max(end - 100, start)
                sentence_break = text.rfind(('.', '!', '?'), search_start, end)
                if sentence_break > start:
                    end = sentence_break + 1
                    chunk_text = text[start:end]
            
            chunks.append({
                "text": chunk_text,
                "chunk_index": chunk_index,
                "title": f"Chunk {chunk_index + 1}",
            })
            
            start = end - overlap if end - overlap > start else end
            chunk_index += 1
            
            # Prevent infinite loop
            if chunk_index > 100:
                break
        
        return chunks
    
    @staticmethod
    def identify_topics_and_objectives(text: str) -> List[Dict[str, Any]]:
        """Identify potential topics and learning objectives from syllabus text."""
        topics = []
        
        # Look for common syllabus patterns
        # Topics often start with capital letters or are in bullet points
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if len(line) < 10:
                continue
            
            # Check for topic-like patterns
            if (line[0].isupper() and len(line) < 100) or line.startswith(('•', '-', '·')):
                # Try to extract learning objective verbs
                obj_verbs = ['analyze', 'understand', 'apply', 'evaluate', 'describe', 
                             'implement', 'design', 'compare', 'distinguish']
                line_lower = line.lower()
                found_verb = None
                for verb in obj_verbs:
                    if verb in line_lower:
                        found_verb = verb
                        break
                
                topics.append({
                    "title": line,
                    "objective": found_verb or "understand",
                    " confidence": 0.7 if found_verb else 0.4,
                })
        
        return topics[:20]  # Limit to 20 topics
    
    @transaction.atomic
    def process_syllabus_upload(self, upload_id: int) -> Dict[str, Any]:
        """Process a syllabus upload: extract text, chunk, identify topics, store embeddings."""
        try:
            upload = SyllabusUpload.objects.get(id=upload_id)
        except SyllabusUpload.DoesNotExist:
            return {"success": False, "error": "Syllabus upload not found"}
        
        # Step 1: Extract text from PDF
        pdf_path = upload.pdf.path
        raw_text = self.extract_text_from_pdf(pdf_path)
        
        if not raw_text:
            upload.extraction_status = "failed"
            upload.save()
            return {"success": False, "error": "No text extracted from PDF"}
        
        # Step 2: Clean the text
        clean_text = self.clean_text(raw_text)
        
        # Step 3: Chunk the text
        chunks = self.chunk_text(clean_text)
        
        # Step 4: Identify topics and objectives
        identified_topics = self.identify_topics_and_objectives(clean_text)
        
        # Step 5: Store chunks and embeddings in vector database
        vector_db = VectorDatabase()
        stored_chunks = []
        
        # Get program and subject from the upload
        program = upload.program
        subject_code = upload.subject.code if upload.subject else ""
        subject_name = upload.subject.name if upload.subject else ""
        
        for chunk in chunks:
            # Store embedding
            result = vector_db.store_embedding(
                content_id=upload.id,
                content_type="pdf_upload",
                chunk_index=chunk["chunk_index"],
                content_text=chunk["text"],
                content_title=upload.title,
                content_program=program,
                content_subject=subject_name,
                content_program_code=subject_code,
                content_subject_code=subject_code,
            )
            
            if result and result.get("success"):
                stored_chunks.append({
                    "chunk_index": chunk["chunk_index"],
                    "text": chunk["text"],
                    "embedding_stored": True,
                })
            else:
                stored_chunks.append({
                    "chunk_index": chunk["chunk_index"],
                    "text": chunk["text"],
                    "embedding_stored": False,
                })
        
        # Step 6: Update the upload record
        upload.extracted_topics = {
            "total_chunks": len(chunks),
            "identified_topics_count": len(identified_topics),
            "extraction_status": "completed",
        }
        # Store the identified topics as JSON
        upload.extracted_topics = identified_topics
        upload.save()
        
        return {
            "success": True,
            "upload_id": upload.id,
            "total_chunks": len(chunks),
            "identified_topics": len(identified_topics),
            "stored_chunks": len([c for c in stored_chunks if c.get("embedding_stored")]),
            "message": f"Processed {len(chunks)} chunks, identified {len(identified_topics)} topics",
        }
