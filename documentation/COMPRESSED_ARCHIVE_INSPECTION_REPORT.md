# Compressed Archive Inspection Report (`Datasets_1.zip`)

**Project:** AI-Based Healthcare Assistance and Disease Prediction System  
**Uploaded Archive:** `Datasets_1.zip` (10,950,761 bytes, standard ZIP format)  
**Staging Directory:** `D:\python_ml_project\data\staging\new_uploads\`  
**Preserved Archive Copy:** `D:\python_ml_project\data\staging\Datasets_1.zip`  
**Inspection Date:** 2026-11-25  

---

## 1. Archive Structure & Security Check

- **Format:** Standard ZIP (`zipfile.ZipFile`).
- **Total Entries:** 13 files at archive root (no nested folders).
- **File Extensions:** 10 `.csv` files, 3 `.ipynb` notebooks.
- **Executable / Untrusted Files:** None (0 `.exe`, `.bat`, `.ps1`, `.sh`, `.dll`, or `.vbs` files).

---

## 2. Contents & Comparison Against `data/incoming/`

Every extracted file was compared against `D:\python_ml_project\data\incoming\` using SHA-256 checksums:

| # | Filename | Uncompressed Size | Format | Present in `data/incoming/`? | SHA-256 Identical? | Status |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `heart_disease_combined.csv` | 58,270 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 2 | `heart_disease_cleveland.csv` | 18,535 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 3 | `Indian Liver Patient Dataset (ILPD).csv` | 23,857 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 4 | `new_model.csv` | 26,297 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 5 | `demographic.csv` | 1,206,856 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 6 | `examination.csv` | 4,729,841 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 7 | `labs.csv` | 8,322,316 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 8 | `diet.csv` | 4,582,708 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 9 | `questionnaire.csv` | 12,414,125 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 10 | `medications.csv` | 1,298,947 B | CSV | Yes | Yes | Already staged & in `data/raw/` |
| 11 | `pima-indians-diabetes.ipynb` | 231,249 B | IPYNB | Yes | Yes | Reference notebook (`data/raw/diabetes.csv` available) |
| 12 | `obesity-level-classification-with-99-accuracy.ipynb` | 5,005,814 B | IPYNB | Yes | Yes | Reference notebook (**CSV missing**) |
| 13 | `blood-cell-cancer-detection.ipynb` | 2,763,566 B | IPYNB | Yes | Yes | Reference notebook (**Image folder missing**) |

---

## 3. Missing Datasets Check

- **Obesity CSV (`ObesityDataSet_raw_and_data_sinthetic.csv`):** **NOT PRESENT** inside `Datasets_1.zip`. Obesity Classification remains **PENDING**.
- **Blood Cell Image Dataset (`bloodcells_dataset/`):** **NOT PRESENT** inside `Datasets_1.zip`. Blood Cell Cancer Image Classification remains **PENDING**.

---

## 4. Conclusion

`Datasets_1.zip` contains an exact, byte-identical archive of the 13 files already inspected and staged in `data/incoming/` and `data/raw/`. No existing files were overwritten, no genuinely new datasets were missed, and Phase 2 EDA (`reports/phase2_eda_summary.json` + 29 charts in `reports/figures/`) is already 100% complete and valid for all available datasets.
