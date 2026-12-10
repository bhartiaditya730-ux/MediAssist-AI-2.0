# Database Backup & Restore Guide (`healthcare_db`)

**Database:** MySQL 8.0 (`healthcare_db`, configured via `.env` `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`)  
**Scripts:** `scripts/backup_database.py`, `scripts/verify_database_backup.py`

---

## 1. Automated Logical Backup

Because `mysqldump` may not be on `PATH` on Windows, `scripts/backup_database.py` uses `mysql-connector-python` and `.env` credentials (no hardcoded passwords) to export:
- `backups/healthcare_db_backup_<UTC_TIMESTAMP>.sql` (schema DDL + batched `INSERT`s)
- `backups/healthcare_db_backup_<UTC_TIMESTAMP>.meta.json` (table count and per-table row counts)
- `backups/healthcare_db_backup_<UTC_TIMESTAMP>.sql.sha256` (SHA-256 integrity digest)

Run:
```powershell
.\venv\Scripts\python.exe scripts\backup_database.py
```

---

## 2. Automated Integrity & Isolated Restore Verification

To verify a backup without touching the primary `healthcare_db` database:
```powershell
.\venv\Scripts\python.exe scripts\verify_database_backup.py
```
This script:
1. Validates the `.sha256` checksum of the latest backup file.
2. Creates an isolated temporary database (`healthcare_db_restore_test`).
3. Executes the SQL dump inside `healthcare_db_restore_test`.
4. Verifies every table exists and every row count matches `.meta.json`.
5. Drops `healthcare_db_restore_test` in a `finally:` block.

---

## 3. Production Restore Procedure (Manual Recovery)

1. Stop FastAPI and Streamlit services.
2. Verify the target backup checksum first (`scripts/verify_database_backup.py --backup-file <path>`).
3. Restore to a staging/target schema using `mysql` client or Python connector after taking a safety backup of the current state.
4. Run `GET /api/ready` and foreign-key integrity checks before reopening traffic.
