# Task 18 – Initial Project Audit (Transformer-Based Healthcare NLP)

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Audit Date:** 2026-12-07

---

## 1. Existing Architecture & Task 16 Baseline

- **Task 16 Medical NLP (`backend/services/medical_nlp_service.py`):** Deterministic offline rule-based pipeline with `SYMPTOM_VOCABULARY` (19 normalized symptoms/conditions), regex duration/severity/frequency/body-location extractors, and clause-scoped negation/uncertainty/resolution/family-attribution (`negation_detection_service.py`).
- **Task 16 Limitations:** Vocabulary-bounded (cannot generalize to unseen medical phrasing or context-dependent semantic classification beyond explicit rules).
- **Existing AI / Security:** JWT/Bearer authentication (`rbac_service.py`), 6 active production ML models (`models/`), Task 15 DNN (`experiments/user_projects/dnn_disease_prediction/`), Task 17 XAI (`experiments/user_projects/explainable_ai/`), and 20 MySQL tables (`healthcare_db`, port `3307`).

---

## 2. Dependency & Hardware Audit

| Resource / Package | Observed Status | Notes |
| --- | --- | --- |
| PyTorch | `2.15.0+cpu` | CPU-only (`cuda: False`, `6` CPU threads) — GPU testing `NOT TESTED` |
| `transformers` | `5.24.1` | Installed |
| `tokenizers` | Installed | Available |
| `sentence_transformers` | `6.3.0` | Installed (`all-MiniLM-L6-v2` cached) |
| `datasets` / `seqeval` | `NOT_INSTALLED` | Can install lightweight `seqeval` / `datasets` if needed, or evaluate with `sklearn` + entity-level span matching |
| Hugging Face Hub | Reachable (`200`) | Both `microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext` (PubMedBERT) and `dmis-lab/biobert-base-cased-v1.2` (BioBERT) accessible |
| Local Labeled Clinical NER/Class Corpus | None pre-cached | Must audit/fetch a verified public research dataset or clearly report fine-tuning status |

---

## 3. Proposed Transformer Architecture & Risks

- **Selected Base Model:** `microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext` (PubMedBERT-base, 110M params, trained from scratch on PubMed abstracts + full-text biomedical articles, MIT license) — chosen over general BERT because its WordPiece vocabulary is domain-native to biomedical terms.
- **Safety & Privacy Design:** Isolated under `experiments/user_projects/transformer_healthcare_nlp/`, CPU-safe (`max_length=128`, bounded batch size), never overrides Task 16 negation/temporal/family-attribution logic, never sends patient text to external APIs during inference, and never fabricates supervised fine-tuning metrics if a labeled dataset is unavailable.
- **Implementation Risks:** CPU-only training is slow for large corpora (110M params); therefore any fine-tuning or evaluation must use bounded, reproducible splits and clearly document hardware/dataset constraints.
