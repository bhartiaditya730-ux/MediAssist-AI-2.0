# Task 19 – Initial Project Audit (Advanced Blood Cell Image Classification)

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Audit Date:** 2026-12-07

---

## 1. Existing Baseline Architecture & Verified Performance

- **Model Location:** `experiments/user_projects/blood_cell_classification/candidate_model.joblib` (and `data/user_ml_projects/experiments/blood_cell_classification/`).
- **Algorithm:** Scikit-learn `MLPClassifier` trained on 278-dimensional handcrafted 64×64 RGB + HSV histograms, patch statistics, and gradient features (`backend/services/blood_cell_inference_service.py`).
- **Verified Untouched Test Metrics (`evaluation_results.json`, `n=2,562`):**
  - **Accuracy:** `0.9075` (`90.75%`)
  - **Macro Precision:** `0.8984`
  - **Macro Recall:** `0.8985`
  - **Macro F1:** `0.8983`
- **8 Classes:** `basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`.

---

## 2. Hardware & Dependency Audit

| Resource / Package | Observed Status | Notes |
| --- | --- | --- |
| PyTorch | `2.15.0+cpu` | CPU-only (`cuda: False`, `6` CPU threads) |
| `torchvision` | `NOT_INSTALLED` | Required for ResNet18 / EfficientNet-B0 pretrained weights and image transforms |
| `Pillow` (`PIL`) | Installed | Available |
| `scikit-learn` / `numpy` / `matplotlib` / `plotly` | Installed | Available |

---

## 3. Risks & Implementation Plan

- **CPU Training Budget:** Training full 11,952 images at 224×224 for many epochs on CPU is slow; we must keep the **exact untouched `test_manifest.csv` (`2,562` images)** or stratified evaluation, use fast CPU-optimized architectures (`Custom CNN`, `ResNet18`, `EfficientNet-B0` with frozen/partially-unfrozen backbones and bounded epochs/batch sizes), and never alter `candidate_model.joblib` or production `models/`.
- **Academic Disclaimer:** This is an academic blood-cell image classification prototype, not a cancer diagnosis system or clinically validated diagnostic tool.
