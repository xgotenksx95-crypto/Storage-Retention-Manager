import os
import shutil
import zipfile
from datetime import datetime
import logging

logger = logging.getLogger("storage_manager")

class ArchiveRotator:
    def __init__(self, base_storage_dir: str = "storage"):
        self.storage_dir = base_storage_dir
        self.backup_dir = os.path.join(self.storage_dir, "backups")
        os.makedirs(self.backup_dir, exist_ok=True)

    def process_new_backup(self, source_file_path: str):
        """
        Nimmt eine frisch erstellte Backup-Datei (DB oder JSON) aus dem Hauptordner,
        komprimiert sie als ZIP und verschiebt sie geordnet in den Storage-Ordner.
        """
        if not os.path.exists(source_file_path):
            logger.error(f"Backup-Quelldatei {source_file_path} existiert nicht.")
            return

        try:
            # 1. Zielordner basierend auf aktuellem Jahr/Monat erstellen (Ordnung!)
            monat_ordner = datetime.now().strftime("%Y-%m")
            ziel_pfad = os.path.join(self.backup_dir, monat_ordner)
            os.makedirs(ziel_pfad, exist_ok=True)

            # 2. Dateinamen für das ZIP-Archiv vorbereiten
            dateiname = os.path.basename(source_file_path)
            zeitstempel = datetime.now().strftime("%H-%M-%S")
            zip_name = f"backup_{zeitstempel}_{dateiname}.zip"
            zip_vollständiger_pfad = os.path.join(ziel_pfad, zip_name)

            # 3. Datei komprimieren (Spart massiv Platz bei SQLite)
            with zipfile.ZipFile(zip_vollständiger_pfad, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(source_file_path, arcname=dateiname)

            # 4. Die originale, unkomprimierte Datei aus dem Hauptordner löschen
            os.remove(source_file_path)
            logger.info(f"Sicherung erfolgreich archiviert und komprimiert: {zip_vollständiger_pfad}")

        except Exception as e:
            logger.error(f"Fehler bei der Archivierung: {e}")

    def enforce_retention_limit(self, max_files: int = 20):
        """
        Sorgt dafür, dass nicht unendlich viele Backups die Festplatte füllen.
        Löscht die ältesten ZIP-Dateien, wenn das Limit überschritten wird.
        """
        alle_backups = []
        
        # Alle ZIPs in den Unterordnern suchen
        for root, _, files in os.walk(self.backup_dir):
            for file in files:
                if file.endswith(".zip"):
                    vollpfad = os.path.join(root, file)
                    alle_backups.append((vollpfad, os.path.getmtime(vollpfad)))

        # Sortieren nach Änderungsdatum (älteste zuerst)
        alle_backups.sort(key=lambda x: x[1])

        # Wenn wir mehr Dateien haben als erlaubt, die ältesten löschen
        if len(alle_backups) > max_files:
            dateien_zu_viel = len(alle_backups) - max_files
            for i in range(dateien_zu_viel):
                datei_zum_löschen = alle_backups[i][0]
                os.remove(datei_zum_löschen)
                logger.info(f"[Retention] Altes Backup gelöscht: {datei_zum_löschen}")
