# Data Directory — MediAssist AI 2.0

Raw datasets, staging archives, and patient/clinical CSVs are excluded from Git via `.gitignore` to respect third-party dataset licenses, redistribution terms, and GitHub storage limits.

## Datasets Used (Download from Official Sources)
1. **PIMA Indians Diabetes (`diabetes.csv`):** 768 rows, 8 features, binary `Outcome` — UCI / Kaggle Pima Indians Diabetes Database.
2. **UCI Chronic Kidney Disease (`new_model.csv`):** 400 rows, 13 features, binary `Class` — UCI ML Repository CKD derivative.
3. **Heart Disease (Cleveland & Combined):** 13 clinical features — UCI Heart Disease Dataset.
4. **Indian Liver Patient Dataset (ILPD):** 10 biochemical features — UCI ML Repository.
5. **NHANES Cardiometabolic:** 8 demographic/anthropometric/lab features — CDC NHANES.
6. **Blood Cell Microscopy Images (`blood_cell_images/`):** 8-class peripheral blood cell dataset (`basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`) — Mendeley Data (Acevedo et al.).
7. **Obesity Level Classification (`ObesityDataSet_raw_and_data_sinthetic.csv`):** **Not included / BLOCKED** — UCI / Kaggle Obesity Dataset (must be downloaded manually if integrating).

See [MODEL_AND_DATASET_PUBLICATION_GUIDE.md](../documentation/MODEL_AND_DATASET_PUBLICATION_GUIDE.md) for dataset licensing and preprocessing details.
