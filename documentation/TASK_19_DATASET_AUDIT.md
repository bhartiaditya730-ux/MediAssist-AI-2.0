# Task 19 – Blood Cell Dataset Audit & Preprocessing Strategy

**Dataset Directory:** `data/user_ml_projects/datasets/blood_cell_images/`  
**Manifests:** `experiments/user_projects/blood_cell_classification/{train,val,test}_manifest.csv`

---

## 1. Dataset Quality & Split Integrity

- **Total Valid Deduplicated Images:** `17,075` (`11,952` train / `2,561` validation / `2,562` test, stratified 70/15/15 split with `random_state=42`).
- **Deduplication & Corruption (`duplicates_report.json`):** `17` exact SHA-256 duplicates removed and `1` corrupt file skipped prior to splitting; zero duplicate leakage across splits.
- **Image Properties:** `JPEG` RGB images (`64×64` and `63×64` observed in sample audit).
- **Class Imbalance (`train_manifest.csv`, `11,952`):**
  - `neutrophil`: `2,329` | `eosinophil`: `2,178` | `ig`: `2,024` | `platelet`: `1,644`
  - `erythroblast`: `1,086` | `monocyte`: `993` | `lymphocyte`: `850` | `basophil`: `848`
  - Imbalance ratio (`max/min`): `2.75:1` → addressed with inverse-frequency class weights in `nn.CrossEntropyLoss(weight=class_weights)`.

---

## 2. Preprocessing & Augmentation

- **Custom CNN (`128×128` or `224×224` RGB):** `Resize((224, 224))`, `RandomHorizontalFlip(0.5)`, `RandomRotation(10)`, `ColorJitter(brightness=0.1, contrast=0.1)` on training only; deterministic `Resize((224, 224))` + normalization on validation and untouched test sets.
- **ResNet18 & EfficientNet-B0 (`224×224` RGB):** Standard ImageNet normalization (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`).
