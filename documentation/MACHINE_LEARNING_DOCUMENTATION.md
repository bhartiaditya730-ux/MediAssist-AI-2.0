# Machine Learning Documentation: Model Pipelines & Evaluation

**Project Title:** AI-Based Healthcare Assistance and Disease Prediction System  
**ML Framework:** Scikit-Learn 1.6+  
**Data Processing:** Pandas, NumPy  
**Visualization:** Matplotlib, Seaborn  
**Serialization:** Joblib  
**Total Experiments Conducted:** 4 Independent Datasets (No cross-contamination)  

---

## 1. Machine Learning Methodology Overview

All machine learning workflows adhere to rigorous clinical data science standards:
1. **Isolated Data Partitions:** Datasets are maintained independently in [data/](file:///D:/python_ml_project/data/). Classification tasks are strictly separated from regression tasks.
2. **Leakage-Free Feature Transformers:** All scaling, one-hot encoding, and imputations are fitted exclusively on the 80% training splits via `scikit-learn.pipeline.Pipeline` and `ColumnTransformer`. Test splits remain pristine until final evaluation.
3. **Model Selection Protocol:** Candidate architectures are evaluated via 5-Fold Stratified Cross-Validation on the training partition. Model selection is based on cross-validation metrics ($F_1$-score for classification, $R^2$ for regression), preventing test-set overfitting.
4. **Baseline Benchmarks:** Every model is evaluated against a naive heuristic baseline (`DummyClassifier` with `most_frequent` strategy or `DummyRegressor` with `mean` strategy).

---

## 2. Experiment A: PIMA Indian Diabetes (`diabetes.csv`)

### 2.1 Dataset Profile
- **Source:** National Institute of Diabetes and Digestive and Kidney Diseases (Kaggle benchmark).
- **Physical Location:** [data/diabetes.csv](file:///D:/python_ml_project/data/diabetes.csv)
- **Record Count:** 768 rows, 9 columns.
- **Target Variable:** `Outcome` (Binary: `0` = Negative, `1` = Diabetic).
- **Class Distribution:** 500 Non-Diabetic (65.1%), 268 Diabetic (34.9%).
- **Feature Set:**
  1. `Pregnancies`: Number of times pregnant.
  2. `Glucose`: Plasma glucose concentration at 2 hours in an oral glucose tolerance test.
  3. `BloodPressure`: Diastolic blood pressure (mm Hg).
  4. `SkinThickness`: Triceps skin fold thickness (mm).
  5. `Insulin`: 2-Hour serum insulin (mu U/ml).
  6. `BMI`: Body mass index ($\text{weight in kg}/(\text{height in m})^2$).
  7. `DiabetesPedigreeFunction`: Diabetes pedigree genetic scoring function.
  8. `Age`: Patient age in years.

### 2.2 Data Cleaning & Preprocessing
- **Missing Value Handling:** Biological zeros in `Glucose` (5), `BloodPressure` (35), `SkinThickness` (227), `Insulin` (374), and `BMI` (11) represent missing clinical observations. These were replaced with `np.nan` and imputed using `SimpleImputer(strategy='median')` fitted strictly on `X_train`.
- **Feature Scaling:** `StandardScaler` applied to all 8 standardized numeric continuous features.
- **Split Configuration:** 80% Train ($N=614$), 20% Test ($N=154$), stratified by `Outcome`, random state = 42.

### 2.3 5-Fold Cross-Validation Model Selection
| Model Candidate | Mean CV $F_1$-Score | Std Dev ($F_1$) | Status |
| :--- | :--- | :--- | :--- |
| **Baseline (Most Frequent)** | 0.0000 | 0.0000 | Naive Baseline |
| **Logistic Regression ($C=1.0$)** | **0.6545** | **0.0244** | **Selected Winner (Robust, Linear)** |
| Support Vector Machine (RBF kernel) | 0.6485 | 0.0187 | Runner-up |
| Random Forest (100 estimators) | 0.6324 | 0.0213 | Candidate |
| Gradient Boosting (100 estimators) | 0.6229 | 0.0096 | Highly stable |

### 2.4 Final Evaluation on Untouched Test Set ($N=154$)
*Test set ground truth: 100 Non-Diabetic, 54 Diabetic.*

| Model Architecture | Accuracy | Precision | Recall | $F_1$-Score | ROC-AUC | PR-AUC | Brier Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Baseline (Most Frequent)** | 64.94% | 0.00% | 0.00% | 0.00% | 0.5000 | 0.3506 | 0.3506 |
| **Logistic Regression (Selected)** | **70.78%** | **60.00%** | **50.00%** | **54.55%** | **0.8130** | **0.6733** | **0.1754** |
| Support Vector Machine | 74.03% | 65.22% | 55.56% | 60.00% | 0.7964 | 0.6615 | 0.1741 |
| Random Forest | 72.73% | 62.50% | 55.56% | 58.82% | 0.8076 | 0.6872 | 0.1802 |
| Gradient Boosting | 77.92% | 71.74% | 61.11% | 66.00% | 0.8309 | 0.7115 | 0.1652 |

**Test Confusion Matrix (Logistic Regression):**
- True Negatives (TN): 82
- False Positives (FP): 18
- False Negatives (FN): 27
- True Positives (TP): 27

### 2.5 Experiment A Limitations
- Sample size is limited ($N=768$).
- High rate of missing values in `Insulin` (48.7%) and `SkinThickness` (29.6%) limits positive case sensitivity to 50.00% at default decision threshold.

---

## 3. Experiment B: Large Clinical Diabetes (`diabetes_prediction_dataset.csv`)

### 3.1 Dataset Profile
- **Source:** Electronic Health Records (EHR) Clinical Cohort (100,000 entries).
- **Physical Location:** [data/diabetes_prediction_dataset.csv](file:///D:/python_ml_project/data/diabetes_prediction_dataset.csv)
- **Record Count:** 100,000 raw rows $\rightarrow$ **96,146 unique rows** after deduplication.
- **Target Variable:** `diabetes` (Binary: `0` = Negative, `1` = Diabetic).
- **Class Imbalance:** 87,664 Non-Diabetic (91.18%), 8,482 Diabetic (8.82%).
- **Feature Set:**
  1. `gender`: Categorical (`Female`, `Male`, `Other`).
  2. `age`: Numeric continuous (1 to 80 years).
  3. `hypertension`: Binary indicator (`0` = No, `1` = Yes).
  4. `heart_disease`: Binary indicator (`0` = No, `1` = Yes).
  5. `smoking_history`: Categorical (`never`, `current`, `former`, `ever`, `not current`, `No Info`).
  6. `bmi`: Body Mass Index ($\text{kg}/\text{m}^2$).
  7. `HbA1c_level`: Hemoglobin A1c percentage (glycated hemoglobin biomarker).
  8. `blood_glucose_level`: Blood sugar concentration in mg/dL.

### 3.2 Data Cleaning & Preprocessing
- **Deduplication:** 3,854 duplicate patient records removed.
- **Categorical Preservation:** 35,816 records with `smoking_history = 'No Info'` were preserved as an independent informative category encoded via `OneHotEncoder(handle_unknown='ignore')`.
- **Numeric Scaling:** Standardized continuous features (`age`, `bmi`, `HbA1c_level`, `blood_glucose_level`) via `StandardScaler`.
- **Imbalance Handling:** Tree algorithms configured with balanced class weighting (`class_weight='balanced'`) to assign proportional penalties on minority positive diabetes errors.
- **Split Configuration:** 80% Train ($N=76,916$), 20% Test ($N=19,230$), stratified by `diabetes`, random state = 42.

### 3.3 5-Fold Cross-Validation Model Selection
| Model Candidate | Mean CV $F_1$-Score | Std Dev ($F_1$) | Status |
| :--- | :--- | :--- | :--- |
| Baseline (Most Frequent) | 0.0000 | 0.0000 | Completely misses positive class |
| Logistic Regression (`balanced`) | 0.5800 | 0.0018 | Linear baseline |
| Decision Tree (`balanced`, depth=10) | 0.5875 | 0.0071 | Rule-based |
| Random Forest (`balanced`, 100 trees) | 0.6371 | 0.0064 | Ensemble bagging |
| **HistGradientBoosting (`balanced`)** | **0.6414** | **0.0069** | **Selected Winner (Highest $F_1$, Scalable)** |

### 3.4 Final Evaluation on Untouched Test Set ($N=19,230$)
*Test set ground truth: 17,534 Non-Diabetic, 1,696 Diabetic.*

| Model Architecture | Accuracy | Precision | Recall (Sensitivity) | $F_1$-Score | ROC-AUC | PR-AUC | Brier Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Baseline (Most Frequent)** | 91.18% | 0.00% | 0.00% | 0.00% | 0.5000 | 0.0882 | 0.0882 |
| **Logistic Regression (`balanced`)** | 88.45% | 42.51% | 87.97% | 57.32% | 0.9601 | 0.8166 | 0.0854 |
| **Decision Tree (`balanced`)** | 87.07% | 39.97% | 92.92% | 55.90% | 0.9713 | 0.8496 | 0.0962 |
| **Random Forest (`balanced`)** | 90.18% | 47.03% | 90.15% | 61.82% | 0.9743 | 0.8748 | 0.0664 |
| **HistGradientBoosting (`balanced`)**| **90.38%** | **47.65%** | **91.27%** | **62.61%** | **0.9772** | **0.8820** | **0.0589** |

**Test Confusion Matrix (HistGradientBoosting):**
- True Negatives (TN): 15,833
- False Positives (FP): 1,701
- False Negatives (FN): **148** (Only 8.7% false negative miss rate)
- True Positives (TP): **1,548** (91.27% positive patient capture)

### 3.5 Clinical Suitability
With an **ROC-AUC of 0.9772** and a **Brier score of 0.0589**, this model demonstrates exceptional calibration and discrimination. Missing an undiagnosed diabetic patient incurs severe morbidity; the model's 91.27% sensitivity makes it the primary production model in the application.

---

## 4. Experiment C: Lung Cancer Symptoms (`lungcancer.csv`)

### 4.1 Dataset Profile
- **Source:** Survey-based symptom questionnaire dataset.
- **Physical Location:** [data/lungcancer.csv](file:///D:/python_ml_project/data/lungcancer.csv)
- **Record Count:** 3,000 raw rows $\rightarrow$ **2,998 unique rows** (2 duplicates dropped).
- **Target Variable:** `LUNG_CANCER` (Binary: `NO` = 0, `YES` = 1).
- **Class Distribution:** 1,517 YES (50.6%), 1,481 NO (49.4%).
- **Feature Set:**
  - Demographics: `GENDER` (M/F), `AGE` (numeric integer).
  - 13 Survey Symptoms: `SMOKING`, `YELLOW_FINGERS`, `ANXIETY`, `PEER_PRESSURE`, `CHRONIC_DISEASE`, `FATIGUE`, `ALLERGY`, `WHEEZING`, `ALCOHOL_CONSUMING`, `COUGHING`, `SHORTNESS_OF_BREATH`, `SWALLOWING_DIFFICULTY`, `CHEST_PAIN`.

### 4.2 Data Cleaning & Normalization
- Survey indicators in raw CSV ($1 = \text{No/Absent}$, $2 = \text{Yes/Present}$) were mapped to standard binary indicators $0$ and $1$.
- `GENDER` converted to binary indicator ($M = 1$, $F = 0$).
- Standardized numeric transformations via `StandardScaler` inside pipeline.
- Split: 80% Train ($N=2,398$), 20% Test ($N=600$), stratified by target.

### 4.3 5-Fold Cross-Validation Model Selection
| Model Candidate | Mean CV $F_1$-Score | Std Dev ($F_1$) | Status |
| :--- | :--- | :--- | :--- |
| Baseline (Most Frequent) | 0.6718 | 0.0004 | Naive majority predictor |
| Logistic Regression | 0.5309 | 0.0217 | Near-chance level |
| Decision Tree (depth=5) | 0.5133 | 0.0259 | Near-chance level |
| Random Forest (100 trees) | 0.5227 | 0.0243 | Near-chance level |
| **Naive Bayes (GaussianNB)** | **0.5322** | **0.0225** | **Selected Winner (Marginal)** |

### 4.4 Final Evaluation on Untouched Test Set ($N=600$)
*Test set ground truth: 296 No Cancer, 304 Cancer.*

| Model Architecture | Accuracy | Precision | Recall | $F_1$-Score | ROC-AUC | PR-AUC | Brier Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Baseline (Most Frequent)** | 50.67% | 50.67% | 100.00% | 67.26% | 0.5000 | 0.5067 | 0.2496 |
| **Logistic Regression** | 52.00% | 52.35% | 58.55% | 55.28% | 0.5098 | 0.5280 | 0.2520 |
| **Decision Tree** | 50.83% | 51.45% | 52.63% | 52.03% | 0.4988 | 0.4955 | 0.2515 |
| **Random Forest** | 52.00% | 52.52% | 54.93% | 53.70% | 0.5339 | 0.5408 | 0.2505 |
| **Naive Bayes (Selected)** | **51.33%** | **51.78%** | **57.57%** | **54.52%** | **0.5133** | **0.5294** | **0.2510** |

**Test Confusion Matrix (Naive Bayes):**
- True Negatives (TN): 133
- False Positives (FP): 163
- False Negatives (FN): 129
- True Positives (TP): 175

### 4.5 Critical Academic Finding & Ethical Disclosure
The empirical evaluation proves that this 3,000-row dataset consists of synthetic survey noise. With a **Brier score of 0.2510** (mathematically equal to a random 50/50 coin flip, where $0.5^2 = 0.25$) and test accuracy of 51.33%, **no algorithm can extract clinical signal from uncorrelated noise**.

In an academic examination or clinical audit, asserting high predictive accuracy on this dataset would be fraudulent. The system surfaces an explicit educational transparency disclaimer in the user interface advising that symptom checking is demonstrative, and definitive lung cancer screening mandates Low-Dose CT imaging.

---

## 5. Experiment D: Medical Insurance Expense Regression (`medical_insurance.csv`)

### 5.1 Dataset Profile
- **Task Formulation:** Continuous Actuarial Regression (Predicting annual healthcare charges in USD).
- **Physical Location:** [data/medical_insurance.csv](file:///D:/python_ml_project/data/medical_insurance.csv)
- **Record Count:** 1,338 raw rows $\rightarrow$ **1,337 unique rows** (1 duplicate dropped).
- **Target Variable:** `charges` (Continuous float: $\$1,121.87$ to $\$63,770.43$).
- **Feature Set:**
  1. `age`: Numeric integer (18 to 64 years).
  2. `sex`: Categorical (`male`, `female`).
  3. `bmi`: Body Mass Index ($\text{kg}/\text{m}^2$).
  4. `children`: Number of dependent children covered.
  5. `smoker`: Categorical (`yes`, `no`).
  6. `region`: US residential region (`southwest`, `southeast`, `northwest`, `northeast`).

### 5.2 Preprocessing Pipeline
- Categorical features (`sex`, `smoker`, `region`) encoded via `OneHotEncoder(handle_unknown='ignore')`.
- Numeric continuous features (`age`, `bmi`, `children`) normalized via `StandardScaler`.
- Split: 80% Train ($N=1,069$), 20% Test ($N=268$), random state = 42.

### 5.3 5-Fold Cross-Validation Model Selection
| Regressor Candidate | Mean CV $R^2$ Score | Std Dev ($R^2$) | Status |
| :--- | :--- | :--- | :--- |
| **Baseline (Mean Regressor)** | -0.0025 | 0.0015 | Naive benchmark |
| Linear Regression (OLS) | 0.7228 | 0.0283 | Linear baseline |
| Ridge Regression ($\alpha=1.0$) | 0.7228 | 0.0278 | Penalized linear |
| **Random Forest Regressor (100 trees)** | **0.8365** | **0.0304** | **Selected Winner ($+11.4\% R^2$)** |

### 5.4 Final Evaluation on Untouched Test Set ($N=268$)
| Model Architecture | Mean Absolute Error (MAE) | Root Mean Squared Error (RMSE) | $R^2$ Score |
| :--- | :--- | :--- | :--- |
| **Baseline (Mean Regressor)** | \$9,861.80 | \$13,612.43 | -0.0084 |
| **Linear Regression** | \$4,177.05 | \$5,956.34 | 0.8069 |
| **Ridge Regression** | \$4,193.89 | \$5,971.86 | 0.8059 |
| **Random Forest Regressor (Selected)** | **\$2,447.39** | **\$4,327.27** | **0.8981** |

### 5.5 Regression Insights
The Random Forest Regressor captures strong non-linear interactions in healthcare actuarial data, particularly the compounding non-linear interaction between tobacco smoking and high BMI ($\text{BMI} \ge 30$). It achieves an outstanding **$R^2 = 0.8981$**, beating linear models by nearly 10 percentage points and reducing average estimation error to $\$2,447.39$.
