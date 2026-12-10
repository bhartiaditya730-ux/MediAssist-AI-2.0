# Transformer Training & Fine-Tuning Guide

## 1. Transfer Learning & Fine-Tuning

Transfer learning reuses weights pretrained on massive biomedical corpora (PubMed) and adapts them to a downstream task (BC5CDR classification and BIO NER) by attaching a task-specific linear head and updating upper encoder layers (`layers 10–11`) with `AdamW`.

## 2. Reproducible Training Script

Run from `D:\python_ml_project`:
```powershell
.\venv\Scripts\python.exe -u "experiments\user_projects\transformer_healthcare_nlp\train_pubmedbert_bc5cdr.py"
```

## 3. Configuration & Isolation

- **Seed:** `42` | **Max Sequence Length:** `96` | **Batch Size:** `16` | **Epochs:** `2` | **LR:** `5e-4`
- **Artifacts:** Saved strictly under `experiments/user_projects/transformer_healthcare_nlp/{configs,datasets,checkpoints,evaluation}/`.
- **Hardware:** Executed on CPU (`torch 2.15.0+cpu`, `6` threads); GPU training/inference was not available (`NOT TESTED`).
