import os
import json
import logging
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime

from django.conf import settings
from django.db import transaction, connection
from django.core.exceptions import ValidationError

from .embedding_services import EmbeddingService, EmbeddingProvider, EmbeddingProvider as EP

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────
# Vector Database (pgvector) Management
# ──────────────────────────────────────────────────────────────────

class VectorDatabase:
    """Manages vector storage and retrieval using PostgreSQL with pgvector."""
    
    def __init__(self):
        self.using_postgres = "pdvext" in str(connection) or self._check_pgvector()
    
    def _check_pgvector(self) -> bool:
        """Check if pgvector extension is available."""
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 FROM pg_extension WHERE extname = 'vector'")
                return cursor.fetchone() is not None
        except Exception:
            return False
    
    def ensure_pgvector_extension(self) -> bool:
        """Ensure pgvector extension is installed in the database."""
        if not self.using_postgres:
            logger.warning("Not using PostgreSQL - pgvector extension cannot be installed")
            return False
        
        try:
            with connection.schema_editor() as schema_editor:
                schema_editor.create_extension("vector")
            logger.info("pgvector extension installed successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to install pgvector extension: {e}")
            return False
    
    def create_syllabus_embedding_table(self) -> bool:
        """Create the syllabus embeddings table if it doesn't exist."""
        if not self.using_postgres:
            logger.warning("Not using PostgreSQL - cannot create vector table")
            return False
        
        try:
            with connection.schema_editor() as schema_editor:
                schema_editor.create_model(self._get_embedding_model())
            logger.info("Syllabus embedding table created/verified")
            return True
        except Exception as e:
            logger.error(f"Failed to create embedding table: {e}")
            return False
    
    def _get_embedding_model(self):
        """Return the embedding model class for pgvector."""
        from django.db import models
        
        class SyllabusEmbedding(django_models.Model):
            content_id = django_models.UUIDField()
            content_type = django_models.CharField(max_length=50)  # e.g., "topic", "subtopic", "pdf"
            chunk_index = django_models.PositiveIntegerField()
            content_text = django_models.TextField()
            content_title = django_models.CharField(max_length=200, blank=True)
            content_program = django_models.CharField(max_length=20, blank=True)
            content_subject = django_models.CharField(max_length=100, blank=True)
            content_program_code = django_models.CharField(max_length=20, blank=True)
            content_subject_code = django_models.CharField(max_length=20, blank=True)
            embedding = django_models.VectorField(dimensions=EMBEDDING_DIMENSION)
            created_at = django_models.DateTimeField(auto_now_add=True)
            
            class Meta:
                app_label = 'chat'
                # Note: pgvector will create a GIN index automatically for distance ops
                # We'll also create a IVFFlat index for performance
                
            def __str__(self):
                return f"Embedding {self.content_id} - {self.content_title}"
        
        return SyllabusEmbedding
    
    def store_embedding(
        self,
        content_id: int,
        content_type: str,
        chunk_index: int,
        content_text: str,
        content_title: str = "",
        content_program: str = "",
        content_subject: str = "",
        content_program_code: str = "",
        content_subject_code: str = "",
    ) -> Optional[dict]:
        """Store a syllabus content embedding in the vector database."""
        if not self.using_postgres:
            logger.warning("Not using PostgreSQL - cannot store embedding")
            return None
        
        try:
            embedding = EmbeddingService().get_embedding(content_text)
            if embedding is None:
                logger.warning("Failed to generate embedding - skipping storage")
                return None
            
            from .models import Topic, Subtopic, SyllabusSectionI, SyllabusSectionII
            
            # Determine the content program and subject from the models if possible
            # (We'll use the provided parameters)
            
            with transaction.atomic():
                from django.db import connection as django_connection
                
                with django_connection.cursor() as cursor:
                    # Insert the embedding record
                    cursor.execute(
                        """
                        INSERT INTO chat_syllabus_embedding (
                            content_id, content_type, chunk_index, content_text,
                            content_title, content_program, content_subject,
                            content_program_code, content_subject_code, embedding,
                            created_at
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                        """,
                        [
                            content_id,
                            content_type,
                            chunk_index,
                            content_text,
                            content_title,
                            content_program,
                            content_subject,
                            content_program_code,
                            content_subject_code,
                            embedding,
                        ],
                    )
                
                # Also add a GIN index optimization if needed
                # cursor.execute("CREATE INDEX IF NOT EXISTS idx_syllabus_embedding_cosine ON chat_syllabus_embedding USING GIN (embedding vector_cosine_ops)")
                
                # Also consider IVFFlat for large datasets
                # cursor.execute("""
                #     CREATE INDEX IF NOT EXISTS idx_syllabus_embedding_ivfflat 
                #     ON chat_syllabus_embedding USING IVFFLAT (embedding vector_cosine_ops) 
                #     WITH (lists = 100)
                # """)
                
                return {
                    "success": True,
                    "content_id": content_id,
                    "embedding_dimension": len(embedding),
                }
                
        except Exception as e:
            logger.error(f"Failed to store embedding: {e}")
            transaction.set_rollback(True)
            return {"success": False, "error": str(e)}
    
    def semantic_retrieve(
        self,
        query_text: str,
        program: str = None,
        subject: str = None,
        topic: str = None,
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """Retrieve semantically similar syllabus content with filters."""
        if not self.using_postgres:
            logger.warning("Not using PostgreSQL - cannot perform semantic retrieval")
            return []
        
        query_embedding = EmbeddingService().get_embedding(query_text)
        if query_embedding is None:
            logger.warning("Failed to generate query embedding - returning empty results")
            return []
        
        try:
            with connection.cursor() as cursor:
                # Build the WHERE clause based on filters
                filters = ""
                filter_params = [query_embedding, limit]
                
                if program:
                    filters += " AND content_program = %s"
                    filter_params.append(program)
                
                if subject:
                    filters += " AND content_subject = %s"
                    filter_params.append(subject)
                
                if topic:
                    filters += " AND content_title = %s"  # Using title as topic approx
                    filter_params.append(topic)
                
                # Use cosine similarity
                query_sql = f"""
                SELECT 
                    content_id, content_type, chunk_index, content_text,
                    content_title, content_program, content_subject,
                    1 - (embedding <=> %s::vector) AS similarity
                FROM chat_syllabus_embedding
                WHERE embedding %s::vector
                {filters}
                ORDER BY similarity DESC
                LIMIT %s
                """
                
                cursor.execute(query_sql, filter_params)
                results = cursor.fetchall()
                
                formatted_results = []
                for row in results:
                    formatted_results.append({
                        "content_id": row[0],
                        "content_type": row[1],
                        "chunk_index": row[2],
                        "content_text": row[3],
                        "content_title": row[4],
                        "content_program": row[5],
                        "content_subject": row[6],
                        "similarity": float(row[7]),
                    })
                
                return formatted_results
                
        except Exception as e:
            logger.error(f"Semantic retrieval error: {e}")
            return []