# PyTorch DNN Training & Experimentation Guide

## 1. Leak-Free Data Preparation (`dnn_preprocessing_service.py`)

1. **PIMA Zero-Coded Missing Value Handling:** Biologically impossible zeros in `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, and `BMI` are masked to `NaN` prior to splitting.
2. **Stratified 3-Way Split:** Data is split into `Train (70%) / Validation (15%) / Test (15%)` using `stratify=y` and fixed `random_state`.
3. **Training-Only Fitting:** `SimpleImputer` (`median` / `most_frequent`), `StandardScaler`, and `OneHotEncoder` are fitted **only** on `X_train` and applied to `X_val` and `X_test`. The test set remains untouched until final evaluation.

---

## 2. Configurable Hyperparameters

| Parameter | Default | Allowed Range | Purpose |
| --- | --- | --- | --- |
| `hidden_layers` | `[64, 32]` | 1–6 layers | Network depth & width |
| `learning_rate` | `0.001` | `1e-5` – `0.1` | Adam step size |
| `batch_size` | `32` | `4` – `512` | Mini-batch gradient size |
| `epochs` | `60` | `5` – `300` | Maximum training passes |
| `dropout` | `0.2` | `0.0` – `0.85` | Activation dropout regularization |
| `weight_decay` | `1e-4` | `0.0` – `0.1` | L2 regularization penalty |
| `early_stopping_patience` | `10` | `2` – `50` | Validation-loss patience |
| `use_batch_norm` | `True` | `True / False` | Toggle `BatchNorm1d` |

---

## 3. Saved Candidate Artifacts

Every training run creates an isolated directory under `experiments/user_projects/dnn_disease_prediction/<experiment_id>/`:
- `best_model.pt` (PyTorch `state_dict` at lowest validation loss)
- `preprocessor.joblib` (training-fitted `ColumnTransformer`)
- `model_config.json`
- `preprocessing_config.json`
- `dataset_metadata.json`
- `training_history.json`
- `evaluation_results.json`
