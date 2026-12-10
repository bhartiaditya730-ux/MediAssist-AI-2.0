"""
Comprehensive E2E & Unit Test Suite for Task 16: Medical NLP & Intelligent Symptom Extraction.
Tests extraction semantics, negation scope, uncertainty, resolution, family attribution,
validation, authentication, RBAC, and safety rules.
"""

import os
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)
DEMO_PW = os.getenv("DEMO_USER_PASSWORD", "MediAssistDemo#2026")
DEMO_ADMIN_PW = os.getenv("DEMO_ADMIN_PASSWORD", "MediAdminDemo#2026")


def _login(email: str, password: str) -> dict:
    r = client.post("/api/users/login", json={"email": email, "password": password})
    assert r.status_code == 200, f"Login failed for {email}: {r.text}"
    return r.json()


def _extract(headers: dict, text: str) -> dict:
    r = client.post("/api/medical-nlp/extract", headers=headers, json={"text": text})
    assert r.status_code == 200, f"Extract failed for '{text}': {r.text}"
    return r.json()


def _status_map(res: dict) -> dict:
    return {s["normalized_name"]: s["status"] for s in res["symptoms"]}


def test_medical_nlp_e2e() -> None:
    pat = _login("aarav.sharma.demo@example.com", DEMO_PW)
    doc = _login("neha.kulkarni.demo@example.com", DEMO_PW)
    adm = _login("admin.demo@example.com", DEMO_ADMIN_PW)

    h_pat = {"Authorization": f"Bearer {pat['access_token']}"}
    h_doc = {"Authorization": f"Bearer {doc['access_token']}"}
    h_adm = {"Authorization": f"Bearer {adm['access_token']}"}

    # 1. Health & Vocabulary endpoints
    rh = client.get("/api/medical-nlp/health")
    assert rh.status_code == 200 and rh.json()["external_api_required"] is False
    rv = client.get("/api/medical-nlp/symptom-vocabulary")
    assert rv.status_code == 200 and rv.json()["total_normalized_symptoms"] >= 15
    print("PASS: Health & symptom-vocabulary endpoints verified")

    # 2. Unauthenticated & Cross-User Authorization + RBAC
    assert client.post("/api/medical-nlp/extract", json={"text": "I have fever."}).status_code == 401
    r_cross = client.post(
        "/api/medical-nlp/extract",
        headers=h_pat,
        json={"text": "I have fever.", "user_id": doc["user_id"]},
    )
    assert r_cross.status_code == 403
    assert client.post("/api/medical-nlp/extract", headers=h_doc, json={"text": "I have fever.", "user_id": doc["user_id"]}).status_code == 200
    assert client.post("/api/medical-nlp/extract", headers=h_adm, json={"text": "I have fever.", "user_id": adm["user_id"]}).status_code == 200
    print("PASS: Auth (401), Cross-user isolation (403), and Patient/Doctor/Admin RBAC verified")

    # 3. Validation: empty, extremely long, invalid type, malformed
    assert client.post("/api/medical-nlp/extract", headers=h_pat, json={"text": ""}).status_code == 422
    assert client.post("/api/medical-nlp/extract", headers=h_pat, json={"text": "   "}).status_code == 422
    assert client.post("/api/medical-nlp/extract", headers=h_pat, json={"text": "x" * 4500}).status_code == 422
    assert client.post("/api/medical-nlp/extract", headers=h_pat, json={"text": 12345}).status_code == 422
    assert client.post("/api/medical-nlp/extract", headers=h_pat, json={}).status_code == 422
    print("PASS: Empty, oversized, invalid-type, and malformed inputs rejected with 422")

    # 4. Positive, Negative, Uncertain, Resolved, and Negation Scope cases
    assert _status_map(_extract(h_pat, "I have fever.")).get("fever") == "present"
    assert _status_map(_extract(h_pat, "I do not have fever.")).get("fever") == "absent"
    assert _status_map(_extract(h_pat, "No headache.")).get("headache") == "absent"
    assert _status_map(_extract(h_pat, "I might have a fever.")).get("fever") == "uncertain"
    assert _status_map(_extract(h_pat, "I am not sure whether I have a cough.")).get("cough") == "uncertain"
    assert _status_map(_extract(h_pat, "I might have chest pain.")).get("chest pain") == "uncertain"
    assert _status_map(_extract(h_pat, "My fever has stopped.")).get("fever") == "resolved"
    assert _status_map(_extract(h_pat, "I do not have a headache anymore.")).get("headache") == "resolved"
    assert _status_map(_extract(h_pat, "I had fever last week, but it has resolved.")).get("fever") == "resolved"
    assert _status_map(_extract(h_pat, "I do not think I have a cough.")).get("cough") == "absent"

    s_no_both = _status_map(_extract(h_pat, "I have no fever or cough."))
    assert s_no_both.get("fever") == "absent" and s_no_both.get("cough") == "absent"

    s_contrast = _status_map(_extract(h_pat, "I have fever but no cough."))
    assert s_contrast.get("fever") == "present" and s_contrast.get("cough") == "absent"
    print("PASS: All positive, negative, uncertain, resolved, and negation-scope assertions passed")

    # 5. Family-member attribution & Historical condition
    r_mom = _extract(h_pat, "My mother has diabetes, but I do not.")
    assert all(s["status"] != "present" for s in r_mom["symptoms"] if s["normalized_name"] == "diabetes")
    r_dad = _extract(h_pat, "My father has diabetes.")
    assert any(s["normalized_name"] == "diabetes" and s["status"] == "family_history" and s["subject"] == "family_member" for s in r_dad["symptoms"])
    r_hx = _extract(h_pat, "I have a history of asthma.")
    assert _status_map(r_hx).get("asthma") == "historical"
    print("PASS: Family-member attribution and historical condition scope verified")

    # 6. Synonym recognition, Duration, Severity, Frequency, Body Locations
    r_syn = _extract(h_pat, "I have head pain, high temperature, and I am feeling sick for three days.")
    sm_syn = _status_map(r_syn)
    assert sm_syn.get("headache") == "present" and sm_syn.get("fever") == "present" and sm_syn.get("nausea") == "present"
    assert any("three days" in d["original_phrase"].lower() for d in r_syn["duration"])

    r_rich = _extract(
        h_pat,
        "I have a mild headache in my head and severe stomach pain every morning since yesterday, and occasionally dizziness for two weeks."
    )
    assert any(d["normalized"] == "2 weeks" for d in r_rich["duration"])
    assert {"mild", "severe"}.issubset({s["normalized"] for s in r_rich["severity"]})
    assert {"every morning", "occasionally"}.issubset({f["normalized"] for f in r_rich["frequency"]})
    assert {"head", "stomach"}.issubset(set(r_rich["body_locations"]))
    for sym in r_rich["symptoms"]:
        assert sym["confidence"] is None  # never fabricate confidence
    print("PASS: Synonyms, duration, severity, frequency, body locations, and non-fabricated confidence verified")

    # 7. Unsupported medical terms -> no invented symptoms
    r_unsup = _extract(h_pat, "I noticed borborygmus and xanthopsia today.")
    assert r_unsup["symptoms"] == []
    print("PASS: Unsupported medical terms safely yield 0 invented symptoms")


if __name__ == "__main__":
    test_medical_nlp_e2e()
    print("ALL TASK 16 MEDICAL NLP TESTS PASSED")
