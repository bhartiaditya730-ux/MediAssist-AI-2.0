# MediAssist AI – Database Schema Explanation (`DATABASE_SCHEMA_EXPLANATION.md`)

**Database:** `healthcare_db` (MySQL Community Server 8.0.45, Port `3307`, `20` Tables, `18` Foreign Keys)

1. **`users`:** Core accounts (`user_id`, `name`, `email`, `password_hash`, `role` ENUM `patient|doctor|admin`, `is_active`, timestamps).
2. **`patient_profiles`, `health_records`, `prediction_history`:** Patient demographics, symptom/lifestyle logs, and ML prediction history linked to `users.user_id`.
3. **`doctor_profiles`, `doctor_patient_assignments`, `consultation_notes`:** Doctor credentials & `verification_status`, patient consent lifecycle (`assignment_status`, `consent_status`), and doctor-authored clinical notes.
4. **`chat_sessions`, `chat_messages`:** Persistent RAG conversation sessions and messages with `source_metadata`.
5. **`ml_experiments`, `ml_experiment_metrics`, `ml_experiment_parameters`, `ml_governance_decisions`:** Isolated ML comparison runs, metrics, hyperparameters, and admin governance reviews.
6. **`hospitals`, `disease_information`, `medicine_information`, `health_precautions`, `wellness_guidance`:** Healthcare directory (`is_demo`, `verification_status`) and educational knowledge tables.
7. **`audit_logs`, `revoked_tokens`:** Immutable security/governance audit trail and persistent JWT/Bearer `jti` revocation (`jti`, `expires_at`, `revoked_at`).
