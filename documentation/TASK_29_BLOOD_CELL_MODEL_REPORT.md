# Task 29 — Blood Cell Experimental 6-Class Model Report

**Status:** COMPLETED (Experimental Candidate Isolated)  
**Production System Impact:** None (Existing 8-class production/advanced pipeline untouched)

## 1. Objective & Scope Separation
Per `blood-cell-cancer-detection.ipynb` and Task 29 requirements, we trained a separate **6-class experimental PyTorch model** under `models/experimental/blood_cell/` without modifying or excluding classes from the existing **8-class** blood cell classification system (`mlp_baseline`, `custom_cnn`, `resnet18`, `efficientnet_b0`).

### Class Schema Comparison
| System | Classes Included | Excluded Classes |
|---|---|---|
| **Existing 8-Class System** (`experiments/user_projects/advanced_blood_cell_classification/`) | `basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet` | None |
| **Task 29 Experimental 6-Class Model** (`models/experimental/blood_cell/`) | `basophil`, `eosinophil`, `erythroblast`, `lymphocyte`, `monocyte`, `platelet` | `ig`, `neutrophil` |

> [!IMPORTANT]
> Because the 6-class experimental model omits `ig` and `neutrophil`, its accuracy/F1 scores are **not directly interchangeable** with the 8-class production/advanced models and it must not replace the 8-class classifier.

## 2. Dataset & Training Configuration
- **Script:** `scripts/training/train_blood_cell.py`
- **Source manifests:** `data/user_ml_projects/datasets/blood_cell_images/` (`train_manifest.csv`, `val_manifest.csv`, `test_manifest.csv`) filtered to the 6 target classes:
  - Train: `7,599` images (`basophil`: 848, `eosinophil`: 2,178, `erythroblast`: 1,086, `lymphocyte`: 850, `monocyte`: 993, `platelet`: 1,644)
  - Validation: `1,628` images
  - Test: `1,628` images
- **Architecture:** Frozen ImageNet `ResNet18` backbone (`512-d` feature extraction, `224x224` RGB) + trainable PyTorch linear head (`Dropout(0.25) -> Linear(512, 6)`), trained for 25 epochs with class-weighted `CrossEntropyLoss` and `AdamW(lr=2e-3, weight_decay=1e-4)` (`best_epoch=19`, `378.14s` on CPU). Note: per-epoch training curves were not saved separately; `metadata.json` records `best_val_f1_macro`, `train_accuracy`, and `test_*` metrics.
- **Artifacts saved:**
  - `models/experimental/blood_cell/resnet18_6class.pt`
  - `models/experimental/blood_cell/metadata.json`
  - `models/experimental/blood_cell/classification_report.txt`

## 3. Experimental 6-Class Test Set Metrics (`N = 1,628`)
- **Best Validation Macro-F1:** `0.7866` (Epoch 19)
- **Train Accuracy:** `0.8489`
- **Test Accuracy:** `0.8225`
- **Test Macro Precision:** `0.7988`
- **Test Macro Recall:** `0.8018`
- **Test Macro F1:** `0.7918`
- **Test Weighted F1:** `0.8217`
- **Overfit Accuracy Gap (Train - Test):** `0.0264`

### Per-Class Test Metrics
| Class | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|
| `basophil` | 0.6812 | 0.7747 | 0.7249 | 182 |
| `eosinophil` | 0.9281 | 0.8844 | 0.9057 | 467 |
| `erythroblast` | 0.8516 | 0.5690 | 0.6822 | 232 |
| `lymphocyte` | 0.6440 | 0.8846 | 0.7454 | 182 |
| `monocyte` | 0.7788 | 0.7606 | 0.7696 | 213 |
| `platelet` | 0.9091 | 0.9375 | 0.9231 | 352 |

## 4. Comparison vs Existing 8-Class Models
| Model | Class Scope | Test Accuracy | Macro Precision | Macro Recall | Macro F1 |
|---|---|---|---|---|---|
| Existing `mlp_baseline` (64x64 handcrafted) | 8 classes | `0.9075` | `0.8984` | `0.8985` | `0.8983` |
| Existing `resnet18` (full fine-tuned) | 8 classes | `0.8571` | `0.8380` | `0.8391` | `0.8333` |
| Existing `custom_cnn` | 8 classes | `0.8489` | `0.8355` | `0.8483` | `0.8302` |
| Existing `efficientnet_b0` | 8 classes | `0.7471` | `0.7313` | `0.7066` | `0.7015` |
| **Task 29 Experimental `resnet18_6class`** (frozen backbone + MLP head) | **6 classes** | `0.8225` | `0.7988` | `0.8018` | `0.7918` |

## 5. Recommendation
**Do NOT promote.** The existing 8-class `mlp_baseline` (`0.9075` accuracy, `0.8983` macro-F1) and 8-class `resnet18` (`0.8571` accuracy, `0.8333` macro-F1) cover all 8 blood cell categories with higher accuracy and Grad-CAM support (`resnet18`). Keep `resnet18_6class` strictly as an isolated experimental 6-class reference artifact under `models/experimental/blood_cell/`.
