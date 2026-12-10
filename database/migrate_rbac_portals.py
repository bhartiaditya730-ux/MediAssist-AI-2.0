"""
Safe, Idempotent MySQL Migration for Task 4: Doctor & Admin Portals + RBAC + Audit Logging.
Preserves all 14 existing tables, user accounts, and password hashes.
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from backend.database import execute_query, execute_update


def _col_exists(table: str, column: str) -> bool:
    rows = execute_query(
        """
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s AND COLUMN_NAME = %s
        """,
        (table, column),
    )
    return bool(rows)


def _idx_exists(table: str, index_name: str) -> bool:
    rows = execute_query(
        """
        SELECT 1 FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s AND INDEX_NAME = %s
        """,
        (table, index_name),
    )
    return bool(rows)


def run_migration() -> None:
    # 1. Safely extend users table
    added_user_cols = []
    if not _col_exists("users", "role"):
        execute_update("ALTER TABLE users ADD COLUMN `role` ENUM('patient','doctor','admin') NOT NULL DEFAULT 'patient'")
        added_user_cols.append("role")
    if not _col_exists("users", "is_active"):
        execute_update("ALTER TABLE users ADD COLUMN `is_active` TINYINT(1) NOT NULL DEFAULT 1")
        added_user_cols.append("is_active")
    if not _idx_exists("users", "idx_users_role_active"):
        execute_update("CREATE INDEX idx_users_role_active ON users (role, is_active)")

    # 2. doctor_profiles
    execute_update(
        """
        CREATE TABLE IF NOT EXISTS doctor_profiles (
            doctor_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL UNIQUE,
            qualification VARCHAR(150) NOT NULL,
            specialization VARCHAR(150) NOT NULL,
            registration_number VARCHAR(100) NOT NULL UNIQUE,
            registration_authority VARCHAR(150) NOT NULL,
            experience_years INT NOT NULL DEFAULT 0,
            clinic_address TEXT NOT NULL,
            contact_number VARCHAR(30) NOT NULL,
            verification_status ENUM('pending','approved','rejected','suspended') NOT NULL DEFAULT 'pending',
            decision_reason VARCHAR(255) NULL,
            approved_by INT NULL,
            approved_at TIMESTAMP NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_doc_verif (verification_status),
            INDEX idx_doc_spec (specialization),
            CONSTRAINT fk_doc_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            CONSTRAINT fk_doc_approver FOREIGN KEY (approved_by) REFERENCES users(user_id) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
    )

    # 3. doctor_patient_assignments
    execute_update(
        """
        CREATE TABLE IF NOT EXISTS doctor_patient_assignments (
            assignment_id INT AUTO_INCREMENT PRIMARY KEY,
            doctor_id INT NOT NULL,
            patient_id INT NOT NULL,
            assigned_by INT NOT NULL,
            assignment_status ENUM('pending','approved','rejected','revoked') NOT NULL DEFAULT 'pending',
            consent_status ENUM('pending','approved','rejected','revoked') NOT NULL DEFAULT 'pending',
            consent_given_at TIMESTAMP NULL,
            consent_revoked_at TIMESTAMP NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_dpa_doc (doctor_id, assignment_status, consent_status),
            INDEX idx_dpa_pat (patient_id, assignment_status, consent_status),
            CONSTRAINT fk_dpa_doc FOREIGN KEY (doctor_id) REFERENCES doctor_profiles(doctor_id) ON DELETE CASCADE,
            CONSTRAINT fk_dpa_pat FOREIGN KEY (patient_id) REFERENCES users(user_id) ON DELETE CASCADE,
            CONSTRAINT fk_dpa_assigner FOREIGN KEY (assigned_by) REFERENCES users(user_id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
    )

    # 4. consultation_notes
    execute_update(
        """
        CREATE TABLE IF NOT EXISTS consultation_notes (
            note_id INT AUTO_INCREMENT PRIMARY KEY,
            doctor_id INT NOT NULL,
            patient_id INT NOT NULL,
            consultation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            symptoms_recorded TEXT NULL,
            clinical_observations TEXT NOT NULL,
            doctor_notes TEXT NOT NULL,
            follow_up_recommendation TEXT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_cn_doc_pat (doctor_id, patient_id, consultation_date),
            INDEX idx_cn_pat (patient_id, consultation_date),
            CONSTRAINT fk_cn_doc FOREIGN KEY (doctor_id) REFERENCES doctor_profiles(doctor_id) ON DELETE CASCADE,
            CONSTRAINT fk_cn_pat FOREIGN KEY (patient_id) REFERENCES users(user_id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
    )

    # 5. audit_logs
    execute_update(
        """
        CREATE TABLE IF NOT EXISTS audit_logs (
            audit_id INT AUTO_INCREMENT PRIMARY KEY,
            actor_user_id INT NULL,
            actor_role VARCHAR(32) NOT NULL DEFAULT 'anonymous',
            action VARCHAR(100) NOT NULL,
            resource_type VARCHAR(64) NOT NULL,
            resource_id VARCHAR(64) NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            outcome VARCHAR(32) NOT NULL,
            metadata TEXT NULL,
            INDEX idx_audit_actor (actor_user_id, timestamp),
            INDEX idx_audit_action (action, timestamp)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
    )

    # 6. ml_governance_decisions (for Admin ML Model Governance without altering production models)
    execute_update(
        """
        CREATE TABLE IF NOT EXISTS ml_governance_decisions (
            decision_id INT AUTO_INCREMENT PRIMARY KEY,
            experiment_id VARCHAR(64) NOT NULL,
            reviewed_by INT NOT NULL,
            decision ENUM('approved_candidate','rejected','needs_review') NOT NULL,
            review_notes TEXT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_ml_gov_exp (experiment_id),
            CONSTRAINT fk_ml_gov_exp FOREIGN KEY (experiment_id) REFERENCES ml_experiments(experiment_id) ON DELETE CASCADE,
            CONSTRAINT fk_ml_gov_admin FOREIGN KEY (reviewed_by) REFERENCES users(user_id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
    )

    # 7. revoked_tokens (persistent token revocation across server restarts)
    execute_update(
        """
        CREATE TABLE IF NOT EXISTS revoked_tokens (
            jti VARCHAR(64) PRIMARY KEY,
            expires_at INT NOT NULL,
            revoked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_revoked_exp (expires_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
    )

    print(f"Task 4 migration complete. Added user columns: {added_user_cols}")


if __name__ == "__main__":
    run_migration()
