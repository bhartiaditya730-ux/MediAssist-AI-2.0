# EDA Report: Indian Liver Patient Dataset (`Indian Liver Patient Dataset (ILPD).csv`)

## 1. Schema & Dimensions
- **File:** `data/raw/Indian Liver Patient Dataset (ILPD).csv` (583 rows, 11 columns).
- **Target (`is_patient`):** `1` (Liver Patient): **416 (71.36%)**, `2` (Non-Liver Patient): **167 (28.64%)** (Moderate class imbalance ~2.5:1).
- **Gender Distribution:** `Male`: 441 (75.64%), `Female`: 142 (24.36%).
- **Missing Values:** 4 missing values (`0.69%`) in the last feature column (`alkphos` in header, actually `ag_ratio`).
- **Exact Duplicates:** **13 exact duplicate rows** (must be investigated and removed before splitting).

## 2. CRITICAL DATA QUALITY FINDING: Column Header Shift

Inspecting the observed numerical ranges and medians against standard clinical biochemistry reference ranges reveals that **columns 5 through 10 in this CSV file have shifted header names** compared to the standard UCI ILPD specification:

| CSV Column Name | Observed Mean | Observed Median | Observed Min–Max | Clinical Reference Match (Actual Meaning) |
| :--- | :---: | :---: | :---: | :--- |
| `age` | 44.75 | 45.0 | 4 – 90 | **Age (years)** — Correct |
| `gender` | — | — | Male / Female | **Gender** — Correct |
| `tot_bilirubin` | 3.30 | 1.0 | 0.4 – 75.0 | **Total Bilirubin (mg/dL)** — Correct |
| `direct_bilirubin` | 1.49 | 0.3 | 0.1 – 19.7 | **Direct Bilirubin (mg/dL)** — Correct |
| `tot_proteins` | 290.58 | **208.0** | 63 – 2110 | **Actually Alkaline Phosphatase (`alkphos`, U/L)** |
| `albumin` | 80.71 | **35.0** | 10 – 2000 | **Actually SGPT / ALT (`sgpt`, U/L)** |
| `ag_ratio` | 109.91 | **42.0** | 10 – 4929 | **Actually SGOT / AST (`sgot`, U/L)** |
| `sgpt` | 6.48 | **6.6** | 2.7 – 9.6 | **Actually Total Proteins (`tot_proteins`, g/dL)** |
| `sgot` | 3.14 | **3.1** | 0.9 – 5.5 | **Actually Albumin (`albumin`, g/dL)** |
| `alkphos` | 0.95 | **0.93** | 0.3 – 2.8 (4 NaNs) | **Actually Albumin/Globulin Ratio (`ag_ratio`)** |

**Action for Phase 4:** Explicitly rename these 6 columns to their true clinical names before preprocessing and frontend form integration so that patients/clinicians enter real lab values (e.g., Total Proteins ~6.5 g/dL, not 208!).

## 3. Skewness & Outliers
- Enzyme and bilirubin features (`tot_bilirubin`, `direct_bilirubin`, `alkphos`, `sgpt`, `sgot`) are heavily right-skewed with extreme clinical spikes (e.g., `tot_bilirubin` up to 75.0, `sgot` up to 4929). Tree-based models or log-transformations / robust scaling are recommended rather than blindly deleting extreme clinical values.

## 4. Visualizations Generated
- `reports/figures/ilpd_liver_missing_heatmap.png`, `ilpd_liver_correlation_heatmap.png`, `ilpd_liver_histograms.png`, `ilpd_liver_boxplots.png`, `ilpd_liver_target_dist.png`, `ilpd_gender_target.png`.
