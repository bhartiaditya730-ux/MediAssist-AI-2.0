"""
Comprehensive E2E & Unit Test Suite for Task 18: Transformer-Based Healthcare NLP (PubMedBERT).
Covers tokenizer/model loading, classification, BIO NER span reconstruction & subword alignment,
truncation, contextual negation/temporal/family-attribution preservation, security/RBAC,
missing checkpoint handling, reproducibility, and Task 16 regression.
"""

import os
from unittest.mock import patch
from fastapi.testclient import TestClient
import torch

from backend.main import app
from backend.services.transformer_classification_service import classify_medical_text
from backend.services.transformer_ner_service import extract_transformer_ner

client = TestClient(app)
DEMO_PW = os.getenv("DEMO_USER_PASSWORD", "MediAssistDemo#2026")
DEMO_ADMIN_PW = os.getenv("DEMO_ADMIN_PASSWORD", "MediAdminDemo#2026")


def _login(email: str, password: str) -> dict:
    r = client.post("/api/users/login", json={"email": email, "password": password})
    assert r.status_code == 200, f"Login failed for {email}: {r.text}"
    return r.json()


def test_transformer_nlp_e2e() -> None:
    pat = _login("aarav.sharma.demo@example.com", DEMO_PW)
    doc = _login("neha.kulkarni.demo@example.com", DEMO_PW)
    adm = _login("admin.demo@example.com", DEMO_ADMIN_PW)

    h_pat = {"Authorization": f"Bearer {pat['access_token']}"}
    h_doc = {"Authorization": f"Bearer {doc['access_token']}"}
    h_adm = {"Authorization": f"Bearer {adm['access_token']}"}

    # 1. Health & Auth / RBAC / Ownership
    rh = client.get("/api/transformer-nlp/health")
    assert rh.status_code == 200
    assert client.get("/api/transformer-nlp/model-info").status_code == 401
    rmi = client.get("/api/transformer-nlp/model-info", headers=h_pat)
    assert rmi.status_code == 200 and rmi.json()["candidate_status"] == "candidate_isolated"

    assert client.post("/api/transformer-nlp/classify", json={"text": "I have fever."}).status_code == 401
    assert client.post(
        "/api/transformer-nlp/classify",
        headers=h_pat,
        json={"text": "I have fever.", "user_id": doc["user_id"]},
    ).status_code == 403
    assert client.post(
        "/api/transformer-nlp/classify",
        headers=h_doc,
        json={"text": "I have fever.", "user_id": doc["user_id"]},
    ).status_code == 200
    assert client.post(
        "/api/transformer-nlp/classify",
        headers=h_adm,
        json={"text": "I have fever.", "user_id": adm["user_id"]},
    ).status_code == 200
    print("PASS: Health, Auth (401), Cross-user ownership (403), and Patient/Doctor/Admin RBAC verified")

    # 2. Empty, oversized, invalid input types
    assert client.post("/api/transformer-nlp/classify", headers=h_pat, json={"text": ""}).status_code == 422
    assert client.post("/api/transformer-nlp/ner", headers=h_pat, json={"text": "x" * 4500}).status_code == 422
    assert client.post("/api/transformer-nlp/analyze", headers=h_pat, json={"text": 12345}).status_code == 422
    print("PASS: Empty, oversized, and invalid-type inputs rejected with 422")

    # 3. Classification inference & probability sum + reproducibility
    c1 = classify_medical_text("Aspirin-induced hepatotoxicity and hypertension were observed.")
    c2 = classify_medical_text("Aspirin-induced hepatotoxicity and hypertension were observed.")
    assert abs(sum(c1["probabilities"].values()) - 1.0) < 1e-4
    assert c1["predicted_label"] == c2["predicted_label"] and c1["confidence"] == c2["confidence"]
    print(f"PASS: Classification inference & reproducibility ({c1['predicted_label']}, conf={c1['confidence']})")

    # 4. Long text & truncation behavior
    long_txt = " ".join(["hypertension and diabetes mellitus"] * 40)
    c_long = classify_medical_text(long_txt)
    assert c_long["truncated"] is True and c_long["token_count"] == 96
    print("PASS: Long text truncation behavior verified (max_length=96)")

    # 5. NER inference, BIO tag alignment, subword span reconstruction
    ner_txt = "Patient developed hepatotoxicity and cardiomyopathy after taking acetaminophen."
    ner_res = extract_transformer_ner(ner_txt)
    assert len(ner_res["token_alignments"]) > 0
    for ent in ner_res["entities"]:
        # Verify exact substring alignment using reconstructed char spans
        assert ner_txt[ent["start_char"]:ent["end_char"]] == ent["text"]
        assert ent["entity_type"] in ("Disease", "Chemical")
    print(f"PASS: BIO NER & subword character span reconstruction verified (entities={len(ner_res['entities'])})")

    # 6. Hybrid Contextual Analysis (Negation, Historical, Resolved, Family Attribution, Severity, Duration)
    test_cases = [
        ("I have fever and headache.", "fever", "present"),
        ("I do not have fever.", "fever", "absent"),
        ("I might have chest pain.", "chest pain", "uncertain"),
        ("I had fever last week, but it has resolved.", "fever", "resolved"),
        ("My father has diabetes.", "diabetes", "family_history"),
        ("I have a history of asthma.", "asthma", "historical"),
        ("I have severe abdominal pain for three days.", "abdominal pain", "present"),
        ("I do not have a headache anymore.", "headache", "resolved"),
    ]
    for txt, sym, expected_status in test_cases:
        r_an = client.post("/api/transformer-nlp/analyze", headers=h_pat, json={"text": txt})
        assert r_an.status_code == 200, r_an.text
        data = r_an.json()
        rule_syms = {s["normalized_name"]: s["status"] for s in data["contextual_rule_analysis"]["symptoms"]}
        assert rule_syms.get(sym) == expected_status, f"Failed for '{txt}': {rule_syms}"
    print("PASS: All 8 contextual negation/temporal/family-attribution cases preserved in hybrid mode")

    # 7. Task 16 vs Task 18 comparison & evaluation endpoints
    r_cmp = client.post(
        "/api/transformer-nlp/compare",
        headers=h_pat,
        json={"text": "I have severe headache and fever for three days, but I do not have a cough."},
    )
    assert r_cmp.status_code == 200
    cmp_d = r_cmp.json()
    assert "task_16_rule_based" in cmp_d and "task_18_transformer" in cmp_d

    r_ev = client.get("/api/transformer-nlp/evaluation", headers=h_pat)
    assert r_ev.status_code == 200
    assert "classification_evaluation" in r_ev.json() and "ner_evaluation" in r_ev.json()
    print("PASS: Compare and Evaluation endpoints verified")

    # 8. Missing checkpoint handling (503)
    with patch("backend.services.transformer_classification_service.CLS_CKPT_DIR", "nonexistent_dir_xyz"):
        with patch("backend.services.transformer_classification_service._CLS_CACHE", {}):
            r_miss = client.post("/api/transformer-nlp/classify", headers=h_pat, json={"text": "I have fever."})
            assert r_miss.status_code == 503
    print("PASS: Missing checkpoint safely returns HTTP 503")
    print(f"INFO: CPU inference verified | CUDA available={torch.cuda.is_available()}")


if __name__ == "__main__":
    test_transformer_nlp_e2e()
    print("ALL TASK 18 TRANSFORMER NLP TESTS PASSED")
