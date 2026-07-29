import os
import time
from datetime import datetime, timedelta
import logging

logger = logging.getLogger("storage_manager.policy")

class RetentionPolicy:
    """Definiert und erzwingt Lösch- und Aufbewahrungsregeln für Backups."""

    @staticmethod
    def get_expired_files(backup_directory: str, max_age_days: int) -> list[str]:
        """
        Sucht alle Dateien im Verzeichnis, deren Änderungsdatum (mtime)
        älter ist als die erlaubten Tage.
        """
        expired_files = []
        cutoff_date = datetime.now() - timedelta(days=max_age_days)
        cutoff_timestamp = cutoff_date.timestamp()

        # Durchsuche alle Unterordner (z.B. YYYY-MM/)
        for root, _, files in os.walk(backup_directory):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    file_mtime = os.path.getmtime(file_path)
                    if file_mtime < cutoff_timestamp:
                        expired_files.append(file_path)
                except Exception as e:
                    logger.error(f"Fehler beim Prüfen des Dateialters für {file}: {e}")

        return expired_files

    @staticmethod
    def get_surplus_files(backup_directory: str, max_allowed_files: int) -> list[str]:
        """
        Falls der Speicherplatz extrem knapp ist: Garantiert, dass niemals mehr als
        X Backups gleichzeitig existieren, unabhängig von deren Alter.
        Sortiert nach Datum (älteste zuerst).
        """
        all_backups = []
        for root, _, files in os.walk(backup_directory):
            for file in files:
                if file.endswith((".zip", ".gz")):
                    file_path = os.path.join(root, file)
                    try:
                        all_backups.append((file_path, os.path.getmtime(file_path)))
                    except:
                        pass

        # Sortieren: Älteste Datei steht auf Index 0
        all_backups.sort(key=lambda x: x[1])

        if len(all_backups) > max_allowed_files:
            surplus_count = len(all_backups) - max_allowed_files
            # Gib die Pfade der ältesten Überschuss-Dateien zurück
            return [all_backups[i][0] for i in range(surplus_count)]
        
        return []
