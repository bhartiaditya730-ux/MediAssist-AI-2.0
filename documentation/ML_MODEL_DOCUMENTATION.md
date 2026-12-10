# ML & DL Model Documentation — MediAssist AI 2.0

> **Medical Disclaimer:** All models provide **academic screening estimates only**. They are not clinically validated and must never be used for medical diagnosis or treatment.

## 1. Active Production Tabular Models (`models/`)
| Key | Disease Domain | Features | Algorithm | Verified Test Metrics |
|---|---|---:|---|---|
| `diabetes_pima` | Diabetes (PIMA) | 8 | Logistic Regression v2.0.0 | Acc `0.7078`, ROC-AUC `0.8130` |
| `kidney_disease` | Chronic Kidney Disease | 13 | SVM (RBF) | Acc `0.9750`, ROC-AUC `0.9973` |
| `heart_disease` | Heart Disease (Combined) | 13 | Scikit-learn Pipeline | Active & verified |
| `heart_disease_cleveland` | Heart Disease (Cleveland) | 13 | Scikit-learn Pipeline | Active & verified |
| `liver_disease` | Liver Disease (ILPD) | 10 | Scikit-learn Pipeline | Active & verified |
| `nhanes_cardiometabolic` | Cardiometabolic Risk | 8 | Scikit-learn Pipeline | Active & verified |

## 2. Blood Cell Classification (8-Class Primary vs 6-Class Experimental)
| Model | Scope | Test Acc | Macro F1 | Notes |
|---|---|---:|---:|---|
| `mlp_baseline` | 8 classes | `0.9075` | `0.8983` | 64x64 handcrafted features |
| `resnet18` | 8 classes | `0.8571` | `0.8333` | 224x224 RGB + Grad-CAM |
| `custom_cnn` | 8 classes | `0.8489` | `0.8302` | PyTorch CNN + Grad-CAM |
| `efficientnet_b0` | 8 classes | `0.7471` | `0.7015` | 224x224 RGB + Grad-CAM |
| `resnet18_6class` (Task 29 Exp.) | 6 classes (excludes `ig`, `neutrophil`) | `0.8225` | `0.7918` | Isolated candidate; not promoted |

## 3. Task 29 Experimental Tabular Candidates (`models/experimental/`)
- **Diabetes:** Balanced Random Forest (`0.7208` acc, `0.7090` macro-F1, `0.8178` ROC-AUC, `0.1506` overfit gap) vs LR (`0.7078` acc, `0.8130` ROC-AUC, `0.0886` overfit gap). Not auto-promoted.
- **Kidney:** Balanced Random Forest (`1.0000` acc on `n=80` split of pre-imputed `new_model.csv`) vs LR (`0.9750` acc, `0.9980` ROC-AUC). Not auto-promoted.
- **Obesity (`obesity_classification`):** **BLOCKED / NOT TESTED** — dataset missing; endpoint returns HTTP `503`.
