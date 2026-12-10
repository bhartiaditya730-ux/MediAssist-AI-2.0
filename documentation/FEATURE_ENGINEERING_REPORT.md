# Feature Engineering & Exploratory Data Analysis Summary

See [`EXPLORATORY_DATA_ANALYSIS.md`](file:///D:/python_ml_project/documentation/EXPLORATORY_DATA_ANALYSIS.md) and the 29 generated visualizations in `reports/figures/` for full per-dataset statistical profiles.

## Engineered Feature Contracts

1. **Heart Disease (13 features):** `age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal`
2. **PIMA Diabetes (8 features):** `Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age`
3. **Liver Disease ILPD (10 corrected features):** `age, gender, tot_bilirubin, direct_bilirubin, alkphos, sgpt, sgot, tot_proteins, albumin, ag_ratio`
4. **Kidney Disease CKD (13 features):** `Bp, Sg, Al, Su, Rbc, Bu, Sc, Sod, Pot, Hemo, Wbcc, Rbcc, Htn`
5. **NHANES Cardiometabolic (8 non-leaking features):** `RIDAGEYR, gender, BMXBMI, BMXWAIST, BPXSY1, BPXDI1, LBXTC, LBDHDD` (engineered dataset saved at `data/features/nhanes_2013_2014_adults.csv`).
