# PyTorch DNN Evaluation & Baseline Comparison Report

**Methodology:** All models (`Logistic Regression`, `Random Forest`, `Gradient Boosting`, and `PyTorch ANN`) were trained and evaluated on identical stratified `70% / 15% / 15%` splits (`random_state=42`) using the same training-fitted `ColumnTransformer` preprocessing. All reported metrics come from the **untouched test set**.

---

## 1. PIMA Indians Diabetes (`diabetes_pima`)
- **Dataset:** `data/processed/pima_diabetes_clean.csv` (`768` rows: `536` train / `116` val / `116` test; `8` numeric features; binary `Outcome`: `{0: 500, 1: 268}`).
- **Experiment ID:** `dnn_diabetes_pima_cbfcfdf001` (`hidden_layers=[64, 32]`, `epochs=25`, `lr=0.001`, `dropout=0.2`, `weight_decay=1e-4`).

| Model | Test Acc | Precision | Recall | F1-Score | ROC-AUC | Train Acc | Gen Gap | Train Time (s) | Inf Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Logistic Regression | 0.7069 | 0.5789 | 0.5500 | 0.5641 | 0.8345 | 0.7854 | +0.0785 | 0.0027 | 0.2989 |
| Random Forest | 0.7586 | 0.6579 | 0.6250 | 0.6410 | 0.8230 | 1.0000 | +0.2414 | 0.1682 | 18.9103 |
| Gradient Boosting | 0.7672 | 0.6667 | 0.6500 | 0.6582 | 0.8332 | 0.9422 | +0.1750 | 0.0897 | 0.5421 |
| **PyTorch ANN** | **0.7759** | **0.6944** | 0.6250 | 0.6579 | **0.8493** | 0.8097 | **+0.0338** | 0.5328 | **0.2538** |

**Confusion Matrix (PyTorch ANN, PIMA Test Set):** `[[65, 11], [15, 25]]`

---

## 2. Heart Disease – Combined Cohort (`heart_disease`)
- **Dataset:** `data/processed/heart_combined_clean.csv` (`918` rows: `642` train / `138` val / `138` test; `13` clinical features; binary `target`: `{1: 508, 0: 410}`).
- **Experiment ID:** `dnn_heart_disease_563e3177fb` (`hidden_layers=[64, 32]`, `epochs=25`, `lr=0.001`, `dropout=0.2`, `weight_decay=1e-4`).

| Model | Test Acc | Precision | Recall | F1-Score | ROC-AUC | Train Acc | Gen Gap | Train Time (s) | Inf Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Logistic Regression | 0.7899 | 0.7831 | 0.8553 | 0.8176 | 0.8708 | 0.8146 | +0.0247 | 0.0023 | 0.2763 |
| Random Forest | 0.7826 | 0.7805 | 0.8421 | 0.8101 | 0.8916 | 1.0000 | +0.2174 | 0.1776 | 19.3412 |
| Gradient Boosting | 0.8043 | 0.8025 | 0.8553 | 0.8280 | 0.8903 | 0.9221 | +0.1178 | 0.0906 | 0.5755 |
| **PyTorch ANN** | **0.8043** | **0.8025** | **0.8553** | **0.8280** | **0.8983** | 0.8458 | **+0.0415** | 0.8447 | **0.2524** |

**Confusion Matrix (PyTorch ANN, Heart Test Set):** `[[46, 16], [11, 65]]`

---

## 3. Multiclass Verification (`CrossEntropyLoss` + Macro F1)
- Verified on a 3-class tabular dataset (`dnn_task15_mc_1796583865_84446ab259`, `84` train / `18` val / `18` test, `CrossEntropyLoss`, `output_dim=3`), achieving `1.0` test accuracy and `1.0` macro F1 with `0.0` generalization gap.

---

## 4. Key Analytical Takeaways
1. **Regularization Effectiveness:** On both PIMA and Heart Disease, `PyTorch ANN` achieved substantially smaller generalization gaps (`+0.0338` and `+0.0415`) than `Random Forest` (`+0.2414` and `+0.2174`) and `Gradient Boosting` (`+0.1750` and `+0.1178`), demonstrating the benefit of `Dropout`, `BatchNorm1d`, `weight_decay`, and validation-loss early stopping.
2. **Disclaimer:** These results are from public benchmark datasets for educational research only and do not constitute clinical validation.
