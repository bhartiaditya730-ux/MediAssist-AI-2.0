# Task 10 – Blood Cell 8-Class Image Classification Final Report

**Project:** MediAssist AI (`D:\python_ml_project`)  
**Scope:** Academic research prototype for 8-class blood-cell image classification (not a clinically validated diagnostic system).

---

## 1. Dataset Audit, Cleaning & Disjoint Splits

- **Source Archive:** `data/incoming/bloodcells_dataset.zip` (`17.74 MB`, `17,093` entries)
- **Valid Images:** `17,092` `JPEG` `RGB` (`16,889` at `63×64`, `203` at `64×64`)
- **Corrupt / Non-Image Skipped:** `1` | **Exact SHA-256 Duplicates Removed:** `17` (logged in `duplicates_report.json`)
- **Unique Images Split (70 / 15 / 15, `random_state=42`, disjoint SHA-256 verified):**
  - **Train:** `11,952` | **Validation:** `2,561` | **Test (untouched):** `2,562`
- **Preserved 8 Classes (0..7):** `basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`.

---

## 2. Four-Model Validation Comparison (Selected by `val_macro_f1`)

| Model | Train Accuracy | Val Accuracy | Val Macro Precision | Val Macro Recall | Val Macro F1 | Fit Time (s) |
|---|---:|---:|---:|---:|---:|---:|
| `logistic_regression` | `0.9473` | `0.9078` | `0.8976` | `0.9013` | `0.8991` | `70.05` |
| `random_forest` | `1.0000` | `0.8950` | `0.8913` | `0.8769` | `0.8832` | `16.82` |
| `extra_trees` | `1.0000` | `0.8930` | `0.8904` | `0.8727` | `0.8805` | `6.61` |
| **`mlp_classifier` (Selected)** | `0.9917` | **`0.9153`** | **`0.9077`** | **`0.9073`** | **`0.9074`** | `26.17` |

---

## 3. Untouched Test Set Evaluation (`mlp_classifier`, `n = 2,562`)

- **Test Accuracy:** `0.9075` (`90.75%`)
- **Macro Precision:** `0.8984` | **Macro Recall:** `0.8985` | **Macro F1:** `0.8983`

### Per-Class Test Report (`classification_report.txt`)
| Class | Precision | Recall | F1-Score | Support |
|---|---:|---:|---:|---:|
| `basophil` | `0.84` | `0.82` | `0.83` | `182` |
| `eosinophil` | `0.98` | `0.97` | `0.97` | `467` |
| `erythroblast` | `0.94` | `0.93` | `0.94` | `232` |
| `ig` | `0.82` | `0.79` | `0.81` | `434` |
| `lymphocyte` | `0.91` | `0.92` | `0.92` | `182` |
| `monocyte` | `0.79` | `0.82` | `0.80` | `213` |
| `neutrophil` | `0.92` | `0.95` | `0.93` | `500` |
| `platelet` | `0.99` | `0.99` | `0.99` | `352` |

*(Confusion matrix & full per-class floating-point metrics saved in `experiments/user_projects/blood_cell_classification/evaluation_results.json`.)*

---

## 4. Artifacts, Inference, Security & Testing

- **Artifact Locations:** `experiments/user_projects/blood_cell_classification/` and `data/user_ml_projects/experiments/blood_cell_classification/` (`candidate_model.joblib`, `training_config.json`, `evaluation_results.json`, `class_mapping.json`, `train/val/test_manifest.csv`, `duplicates_report.json`, `classification_report.txt`). Production `models/` untouched.
- **Inference & Security:** `backend/services/blood_cell_inference_service.py` + `POST /api/ml-comparison/user-projects/blood_cell_classification/predict` + `GET /api/ml-comparison/user-projects/blood_cell_classification/model-info` enforce Bearer auth (`401`), cross-user isolation (`403`), image format/size/readability validation (`422`), and display the mandatory academic disclaimer.
- **Verification:**
  - All 8 real class inferences passed (`probability_sum ≈ 1.0`).
  - Negative tests (corrupt image, `.txt`, `>10 MB`, missing artifact) passed.
  - Playwright live browser upload -> predict -> 8-class probability bar chart passed (`task10_blood_cell_prediction.png`, `0` page errors).
  - Streamlit `AppTest`: `16/16` passed (`0` exceptions); `0` database orphans.

## 5. Remaining Limitations
- Trained on downsampled `63×64` / `64×64` RGB images using hand-crafted 278-dim features + `MLPClassifier` (`90.75%` test accuracy), not high-resolution `224×224` EfficientNetB3 (`99.58%` notebook figure is not independently claimed).
- Academic research prototype only; not clinically validated.
