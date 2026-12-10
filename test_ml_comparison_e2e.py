"""
Comprehensive E2E Test Suite for Task 2: ML Model Comparison & Analytics Platform.
"""

import os
import shutil
import sys
import requests
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from backend.database import execute_query, execute_update

BACKEND_URL = "http://127.0.0.1:8000"


def _create_temp_user(name: str, email: str, password: str) -> int:
    rows = execute_query("SELECT user_id FROM users WHERE LOWER(email) = %s", (email.lower(),))
    for r in rows:
        _delete_temp_user(r["user_id"])
    requests.post(
        f"{BACKEND_URL}/api/users/register",
        json={"name": name, "email": email, "password": password},
        timeout=10,
    )
    login = requests.post(
        f"{BACKEND_URL}/api/users/login",
        json={"email": email, "password": password},
        timeout=10,
    )
    return int(login.json()["user_id"])


def _delete_temp_user(uid: int) -> None:
    exps = execute_query("SELECT experiment_id FROM ml_experiments WHERE user_id = %s", (uid,))
    for e in exps:
        exp_dir = os.path.join(PROJECT_ROOT, "experiments", e["experiment_id"])
        if os.path.isdir(exp_dir):
            shutil.rmtree(exp_dir, ignore_errors=True)
    execute_update("DELETE FROM ml_experiments WHERE user_id = %s", (uid,))
    execute_update("DELETE FROM users WHERE user_id = %s", (uid,))


def run_tests() -> None:
    # 1. Datasets & Algorithms endpoints
    ds_res = requests.get(f"{BACKEND_URL}/api/ml-comparison/datasets", timeout=10)
    assert ds_res.status_code == 200
    datasets = ds_res.json()
    assert len(datasets) == 6
    print(f"[PASS] Datasets Endpoint: {len(datasets)}/6 active datasets profiled")

    alg_res = requests.get(f"{BACKEND_URL}/api/ml-comparison/algorithms", timeout=10)
    assert alg_res.status_code == 200
    algos = alg_res.json()
    assert "logistic_regression" in algos and "random_forest" in algos and "svm_rbf" in algos
    print(f"[PASS] Algorithms Registry Endpoint: {len(algos)} algorithms listed")

    uid_a = _create_temp_user("ML Exp User A", "mlexp.a@example.com", "MlExpPassA#2026")
    uid_b = _create_temp_user("ML Exp User B", "mlexp.b@example.com", "MlExpPassB#2026")

    try:
        # 2. Run comparison experiment (PIMA + 3 algorithms + randomized_search + 3-fold CV)
        run_res = requests.post(
            f"{BACKEND_URL}/api/ml-comparison/run",
            json={
                "user_id": uid_a,
                "dataset_key": "diabetes_pima",
                "algorithms": ["logistic_regression", "random_forest", "svm_rbf"],
                "test_size": 0.20,
                "cv_folds": 3,
                "tuning_method": "randomized_search",
                "random_state": 42,
                "save_artifacts": True,
            },
            timeout=180,
        )
        assert run_res.status_code == 200, run_res.text
        data = run_res.json()
        assert len(data["results"]) == 3
        for r in data["results"]:
            m = r["metrics"]
            for req_key in ("accuracy", "precision", "recall", "f1_score", "specificity", "roc_auc", "pr_auc", "mcc", "cv_mean", "cv_std", "generalization_gap_f1"):
                assert req_key in m
            assert os.path.exists(os.path.join(PROJECT_ROOT, r["artifact_path"]))
        print(f"[PASS] Fair Comparison Run: batch={data['batch_id']}, best_cv={data['best_cv_candidate']}")

        # 3. MySQL persistence & ownership isolation
        exps_a = requests.get(f"{BACKEND_URL}/api/ml-comparison/experiments", params={"user_id": uid_a}, timeout=10).json()
        assert len(exps_a) == 3
        first_exp_id = exps_a[0]["experiment_id"]

        # User B cannot see or delete User A's experiments
        exps_b = requests.get(f"{BACKEND_URL}/api/ml-comparison/experiments", params={"user_id": uid_b}, timeout=10).json()
        assert len(exps_b) == 0
        del_b = requests.delete(f"{BACKEND_URL}/api/ml-comparison/experiments/{first_exp_id}", params={"user_id": uid_b}, timeout=10)
        assert del_b.status_code == 404
        print("[PASS] MySQL Experiment Persistence & Ownership Isolation")

        # 4. Streamlit AppTest (guest blocked + authenticated render)
        at_guest = AppTest.from_file(os.path.join(PROJECT_ROOT, "frontend/pages/ml_comparison.py"), default_timeout=15).run()
        assert len(at_guest.error) >= 1

        at_user = AppTest.from_file(os.path.join(PROJECT_ROOT, "frontend/pages/ml_comparison.py"), default_timeout=20)
        at_user.session_state["user_id"] = uid_a
        at_user.session_state["user_name"] = "ML Exp User A"
        at_user.run()
        assert not at_user.exception, f"ML Comparison UI exception: {at_user.exception}"
        assert len(at_user.dataframe) >= 1
        print("[PASS] Streamlit AppTest for ml_comparison.py")

    finally:
        _delete_temp_user(uid_a)
        _delete_temp_user(uid_b)
        print("[CLEANUP] Removed temporary ML experiment test users & artifacts.")


if __name__ == "__main__":
    run_tests()
    print("\nALL ML COMPARISON TESTS PASSED SUCCESSFULLY.")
