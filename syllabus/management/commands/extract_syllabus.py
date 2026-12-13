from django.core.management.base import BaseCommand
import os

from chat.ingestion_service import SyllabusIngestionService
from syllabus.models import SyllabusUpload


class Command(BaseCommand):
    help = 'Extract text and topics from a syllabus PDF upload'

    def add_arguments(self, parser):
        parser.add_argument(
            'upload_id',
            type=int,
            help='ID of the SyllabusUpload to process',
        )

    def handle(self, *args, **options):
        upload_id = options['upload_id']
        self.stdout.write(f"Processing syllabus upload ID: {upload_id}")

        upload = SyllabusUpload.objects.get(id=upload_id)
        self.stdout.write(f"Upload: {upload.title} (status: {upload.extraction_status})")

        # Check if already extracted
        if upload.extraction_status == "completed":
            self.stdout.write(
                self.style.WARNING(f"Extraction already completed for this upload.")
            )
            return

        # Check if PDF file exists
        if not upload.pdf_file:
            self.stdout.write(
                self.style.ERROR(f"No PDF file found for upload ID {upload_id}.")
            )
            return

        # Check file exists on disk
        pdf_path = upload.pdf_file.path
        if not os.path.exists(pdf_path):
            self.stdout.write(
                self.style.ERROR(f"PDF file not found at path: {pdf_path}")
            )
            return

        self.stdout.write(f"Extracting from: {pdf_path}")

        # Use the ingestion service
        service = SyllabusIngestionService()

        # Step 1: Extract text from PDF
        self.stdout.write("Step 1: Extracting text from PDF...")
        raw_text = service.extract_text_from_pdf(pdf_path)

        if not raw_text:
            upload.extraction_status = "failed"
            upload.save()
            self.stdout.write(
                self.style.ERROR("No text could be extracted from the PDF.")
            )
            return

        self.stdout.write(f"Extracted {len(raw_text)} characters of raw text")

        # Step 2: Clean the text
        self.stdout.write("Step 2: Cleaning text...")
        clean_text = service.clean_text(raw_text)

        # Step 3: Chunk the text
        self.stdout.write("Step 3: Chunking text...")
        chunks = service.chunk_text(clean_text)
        self.stdout.write(f"Created {len(chunks)} chunks")

        # Step 4: Identify topics and objectives
        self.stdout.write("Step 4: Identifying topics and learning objectives...")
        identified_topics = service.identify_topics_and_objectives(clean_text)
        self.stdout.write(f"Identified {len(identified_topics)} potential topics")

        # Step 5: Store embeddings in vector database
        self.stdout.write("Step 5: Storing embeddings in vector database...")
        vector_db_result = service.process_syllabus_upload(upload_id)

        # Step 6: Update the upload record (already done in process_syllabus_upload)
        upload.refresh_from_db()
        
        self.stdout.write(
            self.style.SUCCESS(
                f"Syllabus extraction complete!\n"
                f"  - Total chunks: {vector_db_result.get('total_chunks', 0)}\n"
                f"  - Identified topics: {vector_db_result.get('identified_topics', 0)}\n"
                f"  - Stored chunks: {vector_db_result.get('stored_chunks', 0)}\n"
                f"  - Status: {upload.extraction_status}"
            )
        )
