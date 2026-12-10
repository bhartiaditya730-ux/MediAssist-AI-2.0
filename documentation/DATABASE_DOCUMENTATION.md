# Database Documentation — MediAssist AI 2.0

- **Engine:** MySQL 8.0 (`InnoDB`, `utf8mb4_unicode_ci`)
- **Database:** `healthcare_db`
- **Verified Integrity:** `20` tables, `18` foreign keys, `0` orphan rows.

```mermaid
erDiagram
    users ||--o| patient_profiles : has
    users ||--o| doctor_profiles : has
    users ||--o{ health_records : owns
    users ||--o{ prediction_history : owns
    users ||--o{ chat_sessions : owns
    chat_sessions ||--o{ chat_messages : contains
    doctor_profiles ||--o{ doctor_patient_assignments : assigned
    users ||--o{ doctor_patient_assignments : patient
    doctor_profiles ||--o{ consultation_notes : authors
    users ||--o{ ml_experiments : runs
    ml_experiments ||--o{ ml_experiment_metrics : logs
    ml_experiments ||--o{ ml_governance_decisions : reviewed
```

## Schema Files
- [healthcare_database.sql](../database/healthcare_database.sql) — Base DDL
- [init_db.py](../database/init_db.py) — Reference data seeding
- [migrate_hospitals.py](../database/migrate_hospitals.py) — Hospital finder schema
- [migrate_rbac_portals.py](../database/migrate_rbac_portals.py) — Doctor/Admin RBAC, consent, audit logs, and token revocation tables
