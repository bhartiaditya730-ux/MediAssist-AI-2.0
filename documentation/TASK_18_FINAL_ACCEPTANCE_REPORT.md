# Task 18 – Final Acceptance Report (Transformer-Based Healthcare NLP)

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Acceptance Date:** 2026-12-07  
**Overall Acceptance Status:** **PASS** *(GPU inference `NOT TESTED` because `torch.cuda.is_available() == False`; CPU inference fully verified)*

---

## 1. Selected Model & Dataset

- **Base Model:** `microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext` (PubMedBERT, MIT License).
- **Dataset:** `tner/bc5cdr` (BioCreative V CDR: `5228` train / `5330` valid / `5865` test; bounded CPU subset `600/200/300`, `max_length=96`, `epochs=2`).
- **Evaluation Results (Untouched Test Set, n=300):**
  - Classification: Accuracy `0.8300`, Macro F1 `0.7966`, Weighted F1 `0.8274`.
  - BIO NER (`seqeval`, 466 entities): Entity Precision `0.7761`, Entity Recall `0.7811`, Entity F1 `0.7786`.

---

## 2. Test & Regression Matrix

| Test / Suite | Executed | Passed / Failed | Exit Code |
| --- | --- | --- | ---: |
| `py_compile` (`backend/**/*.py`, `frontend/**/*.py`) | Yes | `88` / `0` | `0` |
| `test_transformer_nlp_e2e.py` (25-item suite) | Yes | All / `0` | `0` |
| Playwright Transformer NLP UI (`task18_transformer_nlp.png`) | Yes | `1` / `0` (`page_errors: []`) | `0` |
| `test_dnn_experiments_e2e.py` (Task 15) | Yes | All / `0` | `0` |
| `test_medical_nlp_e2e.py` (Task 16) | Yes | All / `0` | `0` |
| `test_xai_e2e.py` (Task 17) | Yes | All / `0` | `0` |
| Existing 6 E2E Suites (`run_task4_1_final_checks.py`) | Yes | `50` pass lines (`6/6`) / `0` | `0` |
| Streamlit `AppTest` (`run_task13_apptest_and_db.py`) | Yes | `18` / `0` | `0` |
| Production Models & MySQL Integrity | Yes | `6/6` models, `18` FKs / `0` orphans, `7/7` users | `0` |
| GPU Inference (`CUDA`) | No (`NOT TESTED`) | `0` / `0` (`cuda: False`) | N/A |

---

## 3. Blocked / Untested Items & Known Limitations

- **Untested:** GPU/CUDA inference (`NOT TESTED` — CPU-only machine).
- **Blocked:** `0` blocked items.
- **Known Limitations:** Bounded CPU training subset (`600/200/300`, `max_length=96`); BC5CDR NER covers `Disease` and `Chemical` spans only, while Task 16 rules govern patient negation, temporal resolution, and family-history attribution. Not clinically validated.
