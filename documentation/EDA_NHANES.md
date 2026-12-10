# EDA Report: NHANES 2013–2014 Health Survey Components

## 1. Component Inventory & Survey Cycle
All six files belong to **NHANES Cycle 8 (`SDDSRVYR = 8`, 2013–2014)** and link via participant identifier `SEQN`:

| Component File | Rows | Columns | Unique `SEQN` | Duplicate `SEQN` Rows | Overall Missing Cells % |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `demographic.csv` | 10,175 | 47 | 10,175 | 0 | 17.17% |
| `questionnaire.csv` | 10,175 | 953 | 10,175 | 0 | 76.34% |
| `examination.csv` | 9,813 | 224 | 9,813 | 0 | 46.18% |
| `labs.csv` | 9,813 | 424 | 9,813 | 0 | 61.14% |
| `diet.csv` | 9,813 | 168 | 9,813 | 0 | 42.76% |
| `medications.csv` (`latin1`) | 20,194 | 13 | 10,175 | 10,019 (Many-to-One) | 46.68% |

## 2. Join & Participant Overlap Analysis
- **Interviewed Cohort (`demographic`, `questionnaire`, `medications`):** 10,175 participants.
- **Mobile Examination Center (MEC) Cohort (`examination`, `labs`, `diet`):** 9,813 participants (362 interviewed participants did not complete MEC exams).
- **Common `SEQN` Across All 6 Components:** **9,813 participants**.
- **Many-to-One (`medications.csv`):** Contains multiple rows per participant (one per reported prescription drug). Requires aggregation if analyzed, and **must NOT be included as predictive features** for disease diagnosis due to direct target leakage (e.g., taking metformin or insulin directly reveals diabetes).

## 3. Special Survey Codes & Target Scoping
- **Survey Weights:** `WTINT2YR` (interview), `WTMEC2YR` (MEC exam), `WTDRD1` (dietary), plus `SDMVSTRA` / `SDMVPSU` for complex survey variance estimation.
- **Special Missing Codes:** Questionnaire variables use `7`/`77` ("Refused") and `9`/`99` ("Don't know"):
  - `DIQ010` (Doctor told you have diabetes): `2.0` (No): 8,841, `1.0` (Yes): 737, `3.0` (Borderline): 185, `9.0`: 5, `7.0`: 1, `NaN`: 406.
  - `BPQ020` (Ever told high blood pressure): `2.0`: 4,285, `1.0`: 2,174, `9.0`: 5, `NaN`: 3,711.
- **Key Lab & Exam Coverage:** `BMXBMI` (9,055 non-null), `BPXSY1` (7,172), `LBXTC` (7,624), `LBXGH` HbA1c (6,643), `LBXSCR` Creatinine (6,553).
- **Recommended Phase 3F Approach:** Build a **scientifically defensible NHANES 2013–2014 Health Analysis & Cardiometabolic Screening Pipeline** joining `demographic + examination + labs + questionnaire` on `SEQN` (excluding `medications.csv` from features, recoding `7/9` to `NaN`, and focusing on adults $\ge 20$ years).

## 4. Visualizations Generated
- `reports/figures/nhanes_seqn_counts.png`
- `reports/figures/nhanes_biomarkers_dist.png`
