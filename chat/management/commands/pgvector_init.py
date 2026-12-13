from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Install pgvector extension in PostgreSQL'

    def handle(self, *args, **options):
        engine = self._get_engine()
        if engine != 'django.db.backends.postgresql':
            self.stdout.write(
                self.style.ERROR(
                    f"Not using PostgreSQL - pgvector extension cannot be installed. "
                    f"Current engine: {engine}"
                )
            )
            return

        try:
            with connection.schema_editor() as schema_editor:
                schema_editor.create_extension("vector")
            self.stdout.write(
                self.style.SUCCESS("pgvector extension installed successfully.")
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"Failed to install pgvector extension: {e}")
            )

    def _get_engine(self):
        """Get the current database engine."""
        try:
            from django.conf import settings
            return settings.DATABASES['default']['ENGINE']
        except Exception:
            return 'django.db.backends.sqlite3'