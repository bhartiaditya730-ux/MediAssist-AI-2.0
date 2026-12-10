# Task 20 – Database Integrity Report

**Database:** MySQL Community Server (`healthcare_db`, port `3307`)  
**Verification Date:** 2026-12-07  
**Status:** **PASS**

---

## 1. Schema, Keys & Relationships

- **Total Tables:** `20` (`audit_logs`, `chat_messages`, `chat_sessions`, `consultation_notes`, `disease_information`, `doctor_patient_assignments`, `doctor_profiles`, `health_precautions`, `health_records`, `hospitals`, `medicine_information`, `ml_experiment_metrics`, `ml_experiment_parameters`, `ml_experiments`, `ml_governance_decisions`, `patient_profiles`, `prediction_history`, `revoked_tokens`, `users`, `wellness_guidance`).
- **Total Foreign Keys:** `18`
- **Orphan Record Audit (`run_task13_apptest_and_db.py`):** `TOTAL_FKS=18 | TOTAL_ORPHANS=0` across every foreign key relationship.
- **Original Users Preservation (`run_task4_1_final_checks.py`):** `7/7` original users intact (`roles: {'patient'}`).
- **Idempotent Migration:** Repeat migration exited `0` (`Added user columns: []`).
- **Token Revocation Table (`revoked_tokens`):** Verified `jti`, `expires_at`, `revoked_at` columns and active logout persistence.
