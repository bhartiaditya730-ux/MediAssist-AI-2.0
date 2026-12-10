# Blood Cell Image Classification – Technical Note (`BLOOD_CELL_CLASSIFICATION_NOTE.md`)

- **Notebook:** `data/user_ml_projects/notebooks/blood-cell-cancer-detection(1).ipynb`
- **Architecture:** EfficientNetB3 transfer learning (`224×224×3` RGB, `batch_size=16`, `10` epochs, `6` classes excluding `ig` and `neutrophil`; notebook reported `8,694` train / `1,304` val / `870` test images and `Bloods.h5`).
- **Clinical Scope Clarification:** Named **Blood Cell Image Classification** (not cancer diagnosis).
- **Local Status:** `notebook_available_dataset_missing` — neither the raw image dataset nor `Bloods.h5` is present locally. Users can upload a validated `.zip` archive of class-labeled `.jpg`/`.png` folders via the **My Trained ML Projects** tab.
