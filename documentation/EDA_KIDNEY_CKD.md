# EDA Report: Chronic Kidney Disease (`new_model.csv`)

## 1. Schema, Target Verification & Dimensions
- **File:** `data/raw/new_model.csv` (400 rows, 14 columns, all numeric).
- **Target (`Class`):** Confirmed to represent **Chronic Kidney Disease (CKD)** (`1` = CKD: 250 [62.5%], `0` = Not CKD: 150 [37.5%]), matching the 400-patient UCI CKD cohort.
- **Feature Meanings:**
  - `Bp`: Blood Pressure (mm/Hg)
  - `Sg`: Specific Gravity (1.005–1.025)
  - `Al`: Albumin (0–5)
  - `Su`: Sugar (0–5)
  - `Rbc`: Red Blood Cells (0/1)
  - `Bu`: Blood Urea (mg/dL)
  - `Sc`: Serum Creatinine (mg/dL)
  - `Sod`: Sodium (mEq/L)
  - `Pot`: Potassium (mEq/L)
  - `Hemo`: Hemoglobin (g/dL)
  - `Wbcc`: White Blood Cell Count (cells/cumm)
  - `Rbcc`: Red Blood Cell Count (millions/cmm)
  - `Htn`: Hypertension (0/1)
- **Missing Values & Duplicates:** 0 explicit NaNs, 0 exact duplicates.

## 2. CRITICAL DATA QUALITY FINDING: Pre-Imputed Dataset
Inspection of value frequencies reveals that `new_model.csv` was **pre-imputed using global dataset means** prior to export:
- `Sod`: exact mean `137.53` appears **87 times** (21.8% of rows).
- `Pot`: exact mean `4.63` appears **88 times** (22.0%).
- `Hemo`: exact mean `12.53` appears **52 times** (13.0%).
- `Wbcc`: exact mean `8406.0` appears **106 times** (26.5%).
- `Rbcc`: exact mean `4.71` appears **131 times** (32.8%).
- `Htn`: non-binary mean `0.37` appears **2 times** (originally missing hypertension values filled with global mean!).

**Impact & Mitigation:**
1. In Phase 4, `Htn` values of `0.37` should be handled cleanly (e.g., rounded or treated as missing/mode-imputed inside training folds).
2. Extreme outliers exist in `Pot` (max 47.0), `Sod` (min 4.5), and `Sc` (max 76.0).
3. Because global means were computed on all 400 rows before our train/test split, evaluation results must explicitly disclose this pre-imputation limitation to avoid overstating generalization.

## 3. Visualizations Generated
- `reports/figures/kidney_ckd_missing_heatmap.png`, `kidney_ckd_correlation_heatmap.png`, `kidney_ckd_histograms.png`, `kidney_ckd_boxplots.png`, `kidney_ckd_target_dist.png`.
