# Medical NLP – Vocabulary, Rules & Maintenance Guide

## 1. Documented Symptom Vocabulary (`medical_ner_service.py`)

The offline rule-based extractor uses `SYMPTOM_VOCABULARY` (19 normalized entries with explicit synonym lists, e.g., `"head pain" -> "headache"`, `"high temperature" -> "fever"`, `"feeling sick" -> "nausea"`).

## 2. Extending the Vocabulary Safely

1. Add a normalized key and explicit synonym list in `SYMPTOM_VOCABULARY`.
2. Never add diagnostic conclusions or treatment recommendations.
3. Re-run `.\venv\Scripts\python.exe -u test_medical_nlp_e2e.py` to verify no regressions in negation scope, uncertainty, or family-history attribution.

## 3. Privacy & Safety Rules

- Raw health descriptions are **never** written to application logs.
- Extracted results are **never** automatically saved to MySQL.
- No patient text is transmitted to external APIs.
- `confidence` is always `null` for rule-based vocabulary matches (no fabricated probabilities).
