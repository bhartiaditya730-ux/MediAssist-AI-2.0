# New Dataset & Notebook Inventory (Phase 1)

**Staging Directory:** `D:\python_ml_project\data\incoming\`  
**Source:** `C:\Users\Aditya\Downloads\`  
**Inventory Date:** 2026-11-25  

---

## 1. Incoming CSV Datasets (10 / 10 Present)

| # | Filename | Size (Bytes) | Shape (Rows x Cols) | Missing Values | Exact Duplicates | Target / Key Identifier | Status & Notes |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| 1 | `heart_disease_combined.csv` | 58,270 | 920 x 15 | 1,759 | 2 | `target` (`{0: 411, 1: 509}`), `source` (`cleveland`: 303, `hungarian`: 294, `va`: 200, `switzerland`: 123) | **Valid.** Contains Cleveland + 3 other cohorts; needs overlap/missingness analysis. |
| 2 | `heart_disease_cleveland.csv` | 18,535 | 303 x 14 | 6 | 0 | `target` (`{0: 164, 1: 139}`) | **Valid.** Clean subset; overlaps with `cleveland` rows in combined dataset. |
| 3 | `Indian Liver Patient Dataset (ILPD).csv` | 23,857 | 583 x 11 | 4 | 13 | `is_patient` (`{1: 416, 2: 167}`) | **Valid (Quality Issue Noted).** Columns `tot_proteins`..`alkphos` appear header-shifted relative to UCI ILPD values; requires verification in Phase 2/3C. |
| 4 | `new_model.csv` | 26,297 | 400 x 14 | 0 | 0 | `Class` (`{1: 250, 0: 150}`) | **Valid.** Preprocessed Chronic Kidney Disease (CKD) schema (`Bp, Sg, Al, Su, Rbc, Bu, Sc, Sod, Pot, Hemo, Wbcc, Rbcc, Htn, Class`). |
| 5 | `demographic.csv` | 1,206,856 | 10,175 x 47 | 82,092 | 0 | `SEQN` (`SDDSRVYR = 8`, NHANES 2013–2014) | **Valid (NHANES).** Participant demographics & survey weights. |
| 6 | `examination.csv` | 4,729,841 | 9,813 x 224 | 1,014,981 | 0 | `SEQN` | **Valid (NHANES).** Physical exam measurements (BP, BMI, body measures). |
| 7 | `labs.csv` | 8,322,316 | 9,813 x 424 | 2,543,758 | 0 | `SEQN` | **Valid (NHANES).** Laboratory biomarkers (glucose, HbA1c, lipids, etc.). |
| 8 | `diet.csv` | 4,582,708 | 9,813 x 168 | 704,978 | 0 | `SEQN` | **Valid (NHANES).** Dietary intake & recall weights. |
| 9 | `questionnaire.csv` | 12,414,125 | 10,175 x 953 | 7,402,414 | 0 | `SEQN` | **Valid (NHANES).** Health questionnaire responses. |
| 10 | `medications.csv` | 1,298,947 | 20,194 x 13 | 122,544 | 20 | `SEQN` (`latin1` encoding) | **Valid (NHANES, Many-to-One).** Requires `latin1` encoding; multiple rows per `SEQN`. Must NOT be leaked into diagnosis features. |

---

## 2. Incoming Jupyter Notebooks (3 / 3 Present) & Companion Data Check

| # | Notebook Filename | Size (Bytes) | Referenced Dataset in Notebook | Companion Data Available? | Pipeline Status |
| :---: | :--- | :---: | :--- | :--- | :--- |
| 1 | `pima-indians-diabetes.ipynb` | 231,249 | `/kaggle/input/pima-indians-diabetes-database/diabetes.csv` | **Yes** (`data/diabetes.csv` & `Downloads/diabetes.csv`, 768 x 9) | **Ready (if `diabetes.csv` retained).** *Audit Note:* Cell 14 in notebook leaks target `Outcome` during median imputation; our pipeline will fix this. |
| 2 | `obesity-level-classification-with-99-accuracy.ipynb` | 5,005,814 | `/kaggle/input/obesity-levels/ObesityDataSet_raw_and_data_sinthetic.csv` (2,111 x 17, target `NObeyesdad`, 7 classes) | **NO — Missing CSV** | **PENDING.** Cannot train without `ObesityDataSet_raw_and_data_sinthetic.csv`. |
| 3 | `blood-cell-cancer-detection.ipynb` | 2,763,566 | `/kaggle/input/blood-cells-image-dataset/bloodcells_dataset/` (multi-class blood cell images) | **NO — Missing Image Dataset** | **PENDING.** Cannot train CNN/EfficientNet without image directory. |
