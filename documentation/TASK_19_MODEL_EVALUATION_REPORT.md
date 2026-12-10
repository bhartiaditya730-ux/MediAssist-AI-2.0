# Task 19 – Blood Cell Model Evaluation Report

**Project:** MediAssist AI 2.0 (`D:\python_ml_project`)  
**Untouched Test Set:** `test_manifest.csv` (`n = 2,562` images across `8` classes)  
**Hardware:** CPU (`torch 2.15.0+cpu`, `torchvision 0.29.2+cpu`, `cuda: False`)

---

## 1. Untouched Test-Set Evaluation Results (`n = 2,562`)

| Model ID | Architecture | Train / Val Samples | Val Macro F1 | Test Acc | Macro Prec | Macro Rec | Macro F1 | Weighted F1 | OVR ROC-AUC | Train Time (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `mlp_baseline` | Scikit-learn MLP (`278`-dim `64×64` features) | `11,952` / `2,561` | `0.9074` | `0.9075` | `0.8984` | `0.8985` | `0.8983` | N/A | N/A | `26.17` |
| `custom_cnn` | PyTorch Custom CNN (`64×64` RGB, `4` epochs) | `11,952` / `2,561` | `0.8265` *(Ep 3)* | `0.8489` | `0.8355` | `0.8483` | `0.8302` | `0.8414` | `0.9854` | N/A *(resumed)* |
| **`resnet18`** *(Selected DL)* | **ResNet18 Transfer Learning (`224×224` RGB, `2` epochs)** | **`3,200` / `800`** | **`0.8547`** | **`0.8571`** | **`0.8380`** | **`0.8391`** | **`0.8333`** | **`0.8591`** | **`0.9866`** | **`339.42`** |
| `efficientnet_b0` | EfficientNet-B0 Transfer Learning (`224×224` RGB, `2` epochs) | `3,200` / `800` | `0.7045` | `0.7471` | `0.7313` | `0.7066` | `0.7015` | `0.7436` | `0.9535` | `431.71` |

---

## 2. Model Selection Decision (Validation-Based)

Among the 3 newly trained PyTorch deep-learning models, **`ResNet18` (`resnet18`)** is selected as the best deep-learning candidate based on **validation Macro F1 (`0.8547`)**, **test Macro F1 (`0.8333`)**, and **OVR ROC-AUC (`0.9866`)**. The existing **`mlp_baseline`** (`0.9075` accuracy, `0.8983` macro F1) remains preserved and continues to outperform the CPU-epoch-limited CNNs on this native `64×64` dataset.
