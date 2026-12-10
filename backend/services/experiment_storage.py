"""
MySQL Experiment Tracking Storage for ML Model Comparison & Analytics.
Stores aggregate metrics, parameters, and technical metadata only (no patient PII).
"""

import json
from typing import Any, Dict, List, Optional
from backend.database import execute_query, execute_update


def ensure_experiment_tables() -> None:
    """Safely create ml_experiments, ml_experiment_metrics, and ml_experiment_parameters."""
    q_exp = """
    CREATE TABLE IF NOT EXISTS ml_experiments (
        experiment_id VARCHAR(64) PRIMARY KEY,
        user_id INT NOT NULL,
        dataset_name VARCHAR(100) NOT NULL,
        dataset_fingerprint VARCHAR(64) NOT NULL,
        algorithm_name VARCHAR(100) NOT NULL,
        experiment_status VARCHAR(32) NOT NULL DEFAULT 'completed',
        target_column VARCHAR(64) NOT NULL,
        configuration_json LONGTEXT NOT NULL,
        metrics_json LONGTEXT NOT NULL,
        artifact_path VARCHAR(255) NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP NULL,
        INDEX idx_ml_exp_user_ds (user_id, dataset_name, created_at),
        CONSTRAINT fk_ml_exp_user
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """
    q_met = """
    CREATE TABLE IF NOT EXISTS ml_experiment_metrics (
        metric_id INT AUTO_INCREMENT PRIMARY KEY,
        experiment_id VARCHAR(64) NOT NULL,
        metric_name VARCHAR(64) NOT NULL,
        metric_value DOUBLE NOT NULL,
        evaluation_split VARCHAR(32) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_ml_met_exp (experiment_id, evaluation_split),
        CONSTRAINT fk_ml_met_exp
            FOREIGN KEY (experiment_id) REFERENCES ml_experiments(experiment_id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """
    q_par = """
    CREATE TABLE IF NOT EXISTS ml_experiment_parameters (
        parameter_id INT AUTO_INCREMENT PRIMARY KEY,
        experiment_id VARCHAR(64) NOT NULL,
        parameter_name VARCHAR(100) NOT NULL,
        parameter_value VARCHAR(255) NOT NULL,
        INDEX idx_ml_par_exp (experiment_id),
        CONSTRAINT fk_ml_par_exp
            FOREIGN KEY (experiment_id) REFERENCES ml_experiments(experiment_id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """
    execute_update(q_exp)
    execute_update(q_met)
    execute_update(q_par)


def save_experiment_record(
    experiment_id: str,
    user_id: int,
    dataset_name: str,
    dataset_fingerprint: str,
    algorithm_name: str,
    target_column: str,
    configuration: Dict[str, Any],
    metrics: Dict[str, Any],
    best_params: Dict[str, Any],
    artifact_path: Optional[str],
    status: str = "completed",
) -> None:
    """Persist an experiment, its scalar metrics, and its hyperparameters in MySQL."""
    ensure_experiment_tables()
    execute_update(
        """
        INSERT INTO ml_experiments (
            experiment_id, user_id, dataset_name, dataset_fingerprint,
            algorithm_name, experiment_status, target_column,
            configuration_json, metrics_json, artifact_path, completed_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
        """,
        (
            experiment_id,
            user_id,
            dataset_name,
            dataset_fingerprint,
            algorithm_name,
            status,
            target_column,
            json.dumps(configuration),
            json.dumps(metrics),
            artifact_path or "",
        ),
    )

    scalar_keys = [
        ("accuracy", "test"),
        ("precision", "test"),
        ("recall", "test"),
        ("f1_score", "test"),
        ("specificity", "test"),
        ("balanced_accuracy", "test"),
        ("roc_auc", "test"),
        ("pr_auc", "test"),
        ("mcc", "test"),
        ("train_accuracy", "train"),
        ("train_f1", "train"),
        ("cv_mean", "cv"),
        ("cv_std", "cv"),
        ("generalization_gap_f1", "gap"),
        ("generalization_gap_acc", "gap"),
        ("training_duration_sec", "runtime"),
    ]
    for m_key, split in scalar_keys:
        val = metrics.get(m_key)
        if isinstance(val, (int, float)):
            execute_update(
                """
                INSERT INTO ml_experiment_metrics (experiment_id, metric_name, metric_value, evaluation_split)
                VALUES (%s, %s, %s, %s)
                """,
                (experiment_id, m_key, float(val), split),
            )

    for p_name, p_val in (best_params or {}).items():
        execute_update(
            """
            INSERT INTO ml_experiment_parameters (experiment_id, parameter_name, parameter_value)
            VALUES (%s, %s, %s)
            """,
            (experiment_id, str(p_name)[:100], str(p_val)[:255]),
        )


def list_user_experiments(user_id: int, dataset_name: Optional[str] = None) -> List[Dict[str, Any]]:
    """List experiments created by user_id, optionally filtered by dataset_name."""
    ensure_experiment_tables()
    if dataset_name:
        rows = execute_query(
            """
            SELECT experiment_id, user_id, dataset_name, dataset_fingerprint,
                   algorithm_name, experiment_status, target_column,
                   configuration_json, metrics_json, artifact_path, created_at, completed_at
            FROM ml_experiments
            WHERE user_id = %s AND dataset_name = %s
            ORDER BY created_at DESC
            LIMIT 100
            """,
            (user_id, dataset_name),
        )
    else:
        rows = execute_query(
            """
            SELECT experiment_id, user_id, dataset_name, dataset_fingerprint,
                   algorithm_name, experiment_status, target_column,
                   configuration_json, metrics_json, artifact_path, created_at, completed_at
            FROM ml_experiments
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT 100
            """,
            (user_id,),
        )

    for r in rows:
        for tk in ("created_at", "completed_at"):
            r[tk] = r[tk].strftime("%Y-%m-%d %H:%M:%S") if r.get(tk) else ""
        r["configuration"] = json.loads(r.pop("configuration_json", "{}") or "{}")
        r["metrics"] = json.loads(r.pop("metrics_json", "{}") or "{}")
    return rows


def delete_user_experiment(experiment_id: str, user_id: int) -> bool:
    """Delete an experiment owned by user_id."""
    ensure_experiment_tables()
    affected = execute_update(
        "DELETE FROM ml_experiments WHERE experiment_id = %s AND user_id = %s",
        (experiment_id, user_id),
    )
    return affected > 0
