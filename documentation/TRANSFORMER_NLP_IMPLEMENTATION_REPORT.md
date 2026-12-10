# Task 18 – Transformer-Based Healthcare NLP Implementation Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Model:** `microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext` (PubMedBERT, MIT License)  
**Dataset:** `tner/bc5cdr` (BioCreative V CDR: `5228` train / `5330` valid / `5865` test)

---

## 1. What Was Built

- **Isolated Fine-Tuning Pipeline (`experiments/user_projects/transformer_healthcare_nlp/train_pubmedbert_bc5cdr.py`):** Fine-tuned PubMedBERT on CPU (`max_length=96`, `batch_size=16`, `epochs=2`, upper 2 encoder layers + task head) for both 3-class biomedical text classification and 5-tag BIO NER (`O`, `B-Chemical`, `B-Disease`, `I-Disease`, `I-Chemical`).
- **Transformer Classification Service (`backend/services/transformer_classification_service.py`):** Tokenization, attention masks, padding/truncation reporting, softmax probabilities, and batch inference.
- **Transformer BIO NER Service (`backend/services/transformer_ner_service.py`):** Token classification with `offset_mapping` for exact character-level subword span reconstruction.
- **Hybrid Contextual Service (`backend/services/transformer_medical_nlp_service.py`):** Pairs PubMedBERT outputs with Task 16's negation, uncertainty, temporal resolution, and family-attribution rules without overriding them.
- **Comparison Service (`backend/services/nlp_comparison_service.py`):** Side-by-side latency and capability comparison between Task 16 and Task 18.
- **Authenticated FastAPI Routes (`backend/routes/transformer_nlp.py`):** `/api/transformer-nlp/{classify, ner, analyze, compare, model-info, evaluation, health}`.
- **Streamlit UI (`frontend/pages/transformer_healthcare_nlp.py`):** Interactive entity highlighting, comparison tables, model metadata, and BC5CDR evaluation metrics.
