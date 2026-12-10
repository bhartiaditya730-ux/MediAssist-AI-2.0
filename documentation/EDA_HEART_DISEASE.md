# EDA Report: Heart Disease Datasets (`heart_disease_combined.csv` & `heart_disease_cleveland.csv`)

## 1. Schema & Dimensions
- **`heart_disease_combined.csv`:** 920 rows, 15 columns (`age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, target, source`).
- **`heart_disease_cleveland.csv`:** 303 rows, 14 columns (same features without `source`).
- **Target Variable (`target`):** Binary (`0` = No significant heart disease, `1` = Heart disease present).
  - Combined: `1`: 509 (55.33%), `0`: 411 (44.67%).
  - Cleveland: `0`: 164 (54.13%), `1`: 139 (45.87%).

## 2. Overlap & Duplicate Verification
- **Cleveland Overlap:** Verified programmatically (`equals()` and row-level tuple intersection). All **303 rows** of `heart_disease_cleveland.csv` are **100% identically present** inside `heart_disease_combined.csv` under `source == 'cleveland'`.
- **Exact Duplicates:** `heart_disease_combined.csv` has **2 exact duplicate rows**; `heart_disease_cleveland.csv` has **0**.
- **Rule:** We will NEVER concatenate `cleveland` and `combined` together (that would duplicate 303 patients and cause severe train/test leakage). Instead, Phase 3A will evaluate Cleveland-only vs. Combined-cleaned separately.

## 3. Missing Values & Cohort-Specific Data Quality
| Cohort (`source`) | Rows | Disease Positive (%) | `chol == 0` | `trestbps == 0` | Missing `ca` | Missing `thal` | Missing `slope` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cleveland` | 303 | 45.87% | 0 | 0 | 4 | 2 | 0 |
| `hungarian` | 294 | 36.05% | 0 | 0 | 291 (99.0%) | 266 (90.5%) | 190 (64.6%) |
| `switzerland` | 123 | 93.50% | **123 (100%)** | 0 | 118 (95.9%) | 52 (42.3%) | 17 (13.8%) |
| `va` | 200 | 74.50% | **49 (24.5%)** | 1 | 198 (99.0%) | 166 (83.0%) | 102 (51.0%) |

- **Critical Quality Finding:** In `switzerland` and `va`, `chol = 0.0` (172 rows total) and `trestbps = 0.0` (1 row) represent unrecorded values, not real physiological measurements. Furthermore, `ca` (66.4% missing overall) and `thal` (52.8% missing overall) are almost completely absent outside Cleveland.
- **IQR Outliers (Combined):** `chol` (183, driven by zeros), `cp` (46), `trestbps` (28), `ca` (20), `oldpeak` (16), `thalach` (2).

## 4. Visualizations Generated
- `reports/figures/heart_combined_missing_heatmap.png`, `heart_combined_correlation_heatmap.png`, `heart_combined_histograms.png`, `heart_combined_boxplots.png`, `heart_combined_target_dist.png`
- `reports/figures/heart_cleveland_*.png` and `heart_source_target_dist.png`
