# Model & Dataset Publication Guide

**Project:** MediAssist AI 2.0  
**License Note:** The MIT License in `LICENSE` applies **only** to original source code in this repository. Third-party datasets, Python packages, and pretrained transformer/vision weights retain their respective upstream licenses.

---

## 1. Datasets & Redistribution Assessment

| Dataset | Source | Samples | Classes / Target | Redistribution Status |
|---|---|---|---|---|
| **PIMA Indians Diabetes** | Kaggle / NIDDK | 768 | Binary `Outcome` (`500` / `268`) | Excluded from Git; download from upstream |
| **UCI CKD (`new_model.csv`)** | UCI ML Repository | 400 | Binary `Class` (`250` / `150`) | Excluded from Git; download from upstream |
| **UCI Heart Disease / Cleveland** | UCI ML Repository | 303+ | Binary target | Excluded from Git; download from upstream |
| **Indian Liver Patient (ILPD)** | UCI ML Repository | 583 | Binary target | Excluded from Git; download from upstream |
| **NHANES Cardiometabolic** | CDC NHANES (Public Domain) | Survey subset | Binary metabolic risk | Excluded from Git; download from CDC |
| **Blood Cell Microscopy** | Mendeley Data (CC BY 4.0) | 17,092+ | 8 cell classes | Excluded from Git (size); download from Mendeley |
| **Obesity Level Dataset** | UCI ML Repository | 2,111 | 7 `NObeyesdad` classes | **Missing locally (`BLOCKED / NOT TESTED`)** |

## 2. Model Artifacts & GitHub Size Limits
- **Transformer Weights (`PubMedBERT`, `~415–418 MB` each):** Exceed GitHub's `100 MB` file limit; excluded via `.gitignore`. Reproduce or pull from Hugging Face (`microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext`).
- **Tabular Pipelines (`*.joblib`) & PyTorch Checkpoints (`*.pt`):** Excluded from Git; reproduce locally using `scripts/training/train_diabetes.py`, `scripts/training/train_kidney.py`, `scripts/training/train_blood_cell.py`, and `experiments/user_projects/advanced_blood_cell_classification/train_advanced_blood_cell.py`.
- **Large File Strategy:** If distributing binary weights in the future, use **GitHub Releases** or **Git LFS** rather than standard Git blobs.
