# 💾 Automated Storage & Retention Manager

A lightweight, automated archiving and data-hygiene framework optimized for local-first software architectures, edge computing devices, and resource-constrained hardware like the Raspberry Pi.

When AI applications generate frequent system backups or database states (e.g., chat context pruning every 50 messages), this framework intercepts raw files, compresses them instantly, organizes them by timeline, and cleans up expired data according to strict safety rules.

---

## 🏗️ Framework Components

This package splits data management into isolated, independently testable pillars:

1. **`backup_compressor.py` (The Pack Engine):** Handles file compression using high-ratio ZIP (`zipfile`) or GZIP (`gzip`) algorithms. This drastically shrinks the file footprint of SQLite `.db` databases or heavy JSON logs.
2. **`retention_policy.py` (The Hygienist):** Evaluates file metrics. It calculates file age based on operating system timestamps and locates over-limit surplus files without changing or interacting with active application data.
3. **`archive_rotator.py` (The Orchestrator):** The face of the API. It coordinates the backup flow into clean monthly directory trees (e.g., `storage/backups/2026-07/`) and automatically triggers the data-hygiene sweep in a single execution line.

---

## 📁 Repository Structure

```text
storage_retention_manager/
│
├── core/
│   ├── __init__.py
│   ├── archive_rotator.py     # Central process coordinator
│   ├── backup_compressor.py   # Compression utilities (ZIP/GZ)
│   └── retention_policy.py    # Time-based & quantity-based cleanup rules
│
├── main.py                    # Standalone verification sandbox
└── README.md
```

---

## 🚀 Quick Start

### 1. Intercepting a new Database Backup

```python
import os
from core.archive_rotator import ArchiveRotator

# Initialize the manager pointing to your central storage directory
storage_manager = ArchiveRotator(base_storage_dir="my_application_storage")

# Trigger an archival workflow right after your database creates a backup file
storage_manager.archive_now(
    source_file="chat_backup_session_5.db", 
    max_age_days=30,   # Automatically delete any backup older than 30 days
    max_files=15       # Enforce hard limit: Keep maximum 15 total backups on disk
)

# Output: Cleans up the main directory, saves zipped copy inside storage/backups/YYYY-MM/
```

---

## 🛠️ Enterprise Benefits

- **Strict Root Directory Cleanliness:** Prevents microservice applications or local AI runtimes from littering the core directory with random runtime dumps.
- **Hardware Protection:** Prevents storage leakage and sudden disk-full crashes on Raspberry Pi servers by enforcing mandatory file compression and retention ceiling limits.
- **High Testability:** The time-based `RetentionPolicy` logic can be verified completely offline with isolated mock paths, removing any dependency on live databases.

---

## 📄 License

This project is licensed under the MIT License.
