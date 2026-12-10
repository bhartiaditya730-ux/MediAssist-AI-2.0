# EDA Report: PIMA Indians Diabetes (`diabetes.csv`)

## 1. Schema & Dimensions
- **File:** `data/raw/diabetes.csv` (768 rows, 9 columns, all numeric).
- **Features:** `Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age`.
- **Target (`Outcome`):** `0` (Non-Diabetic): 500 (65.10%), `1` (Diabetic): 268 (34.90%).
- **Explicit NaNs / Exact Duplicates:** 0 explicit NaNs, 0 exact duplicates.

## 2. Biologically Impossible Zero Values
| Feature | Zero Count | Zero % | Clinical Interpretation |
| :--- | :---: | :---: | :--- |
| `Insulin` | 374 | **48.70%** | Missing 2-hour serum insulin measurement |
| `SkinThickness` | 227 | **29.56%** | Missing triceps skinfold measurement |
| `BloodPressure` | 35 | 4.56% | Missing diastolic BP |
| `BMI` | 11 | 1.43% | Missing BMI |
| `Glucose` | 5 | 0.65% | Missing plasma glucose |

## 3. Statistical Summary & Outliers
- `Glucose`: mean 120.90, median 117.0, max 199.0 (5 IQR outliers due to zeros).
- `Insulin`: mean 79.80, median 30.5, max 846.0 (34 IQR outliers, heavily right-skewed).
- `BMI`: mean 31.99, median 32.0, max 67.1 (19 IQR outliers).
- `DiabetesPedigreeFunction`: median 0.372, max 2.42 (29 IQR outliers).

## 4. Reference Notebook Audit & Limitations
- **Notebook Leakage Warning:** `pima-indians-diabetes.ipynb` (Cell 14) imputes zero values using `df.groupby('Outcome')[col].transform('median')` on the full dataset prior to splitting. Using the target label `Outcome` to impute features causes severe target leakage. Our Phase 4/5 pipeline will replace this with `SimpleImputer(strategy='median')` fitted strictly inside `X_train` via `Pipeline`.
- **Dataset Limitations:** Small sample size ($N=768$), restricted demographic cohort (Pima Indian females $\ge 21$ years old), and nearly 50% missing insulin values.

## 5. Visualizations Generated
- `reports/figures/pima_diabetes_missing_heatmap.png`, `pima_diabetes_correlation_heatmap.png`, `pima_diabetes_histograms.png`, `pima_diabetes_boxplots.png`, `pima_diabetes_target_dist.png`.
