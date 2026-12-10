# MediAssist AI – ML Model Comparison & Evaluation Summary (`ML_MODEL_COMPARISON.md`)

## 1. Six Production Disease Prediction Models (`models/`, Isolated from Experiments)

| Model Key | Dataset | Algorithm / Pipeline | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
|---|---|---|---:|---:|---:|---:|---:|
| `heart_disease` | Heart Combined (918 rows) | Scikit-learn Pipeline | `0.7989` | `0.7876` | `0.8725` | `0.8279` | `0.8894` |
| `heart_disease_cleveland` | Heart Cleveland (303 rows) | Scikit-learn Pipeline | `0.8525` | `0.8065` | `0.8929` | `0.8475` | `0.9448` |
| `diabetes_pima` | PIMA Diabetes (768 rows) | Logistic Regression Pipeline | `0.7078` | `0.6000` | `0.5000` | `0.5455` | `0.8130` |
| `liver_disease` | ILPD Liver (570 rows) | Balanced Random Forest | `0.7018` | `0.8615` | `0.6914` | `0.7671` | `0.7890` |
| `kidney_disease` | Kidney CKD (400 rows, pre-imputed upstream) | Calibrated SVM | `0.9750` | `1.0000` | `0.9600` | `0.9796` | `0.9973` |
| `nhanes_cardiometabolic` | NHANES 2013–2014 (5,581 rows) | Scikit-learn Pipeline | `0.7144` | `0.3150` | `0.7368` | `0.4413` | `0.8005` |

## 2. Isolated 8-Class Blood Cell Image Classification Candidate (`experiments/user_projects/blood_cell_classification/`)
- **Dataset:** `17,075` unique `64×64` RGB images (`11,952` train / `2,561` val / `2,562` test, `random_state=42`).
- **Validation Selection:** `mlp_classifier` (`val_accuracy=0.9153`, `val_macro_f1=0.9074`) beat `logistic_regression` (`0.8991`), `random_forest` (`0.8832`), and `extra_trees` (`0.8805`).
- **Untouched Test Evaluation:** Accuracy `0.9075`, Macro Precision `0.8984`, Macro Recall `0.8985`, Macro F1 `0.8983`.
- **Limitations:** Statistical academic estimates only; not clinically validated.
