import os
import zipfile
import gzip
import shutil
import logging

logger = logging.getLogger("storage_manager.compressor")

class BackupCompressor:
    """Verantwortlich für die ressourcenschonende Komprimierung von Backup-Dateien."""

    @staticmethod
    def to_zip(source_path: str, target_zip_path: str) -> bool:
        """Komprimiert eine Datei (z.B. SQLite .db) in ein Standard-ZIP-Archiv."""
        if not os.path.exists(source_path):
            logger.error(f"Komprimierung fehlgeschlagen: Quelldatei {source_path} existiert nicht.")
            return False
        try:
            filename = os.path.basename(source_path)
            with zipfile.ZipFile(target_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(source_path, arcname=filename)
            return True
        except Exception as e:
            logger.error(f"Fehler bei ZIP-Komprimierung von {filename}: {e}")
            return False

    @staticmethod
    def to_gzip(source_path: str, target_gz_path: str) -> bool:
        """Alternative für Linux-Systeme: Komprimiert via GZIP (ideal für reine Text- oder JSON-Sicherungen)."""
        if not os.path.exists(source_path):
            return False
        try:
            with open(source_path, 'rb') as f_in:
                with gzip.open(target_gz_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            return True
        except Exception as e:
            logger.error(f"Fehler bei GZIP-Komprimierung: {e}")
            return False
