# Advanced Blood Cell Model Comparison

See also [BLOOD_CELL_MODEL_COMPARISON.md](file:///D:/python_ml_project/documentation/BLOOD_CELL_MODEL_COMPARISON.md) and [TASK_19_MODEL_EVALUATION_REPORT.md](file:///D:/python_ml_project/documentation/TASK_19_MODEL_EVALUATION_REPORT.md).

## Summary of Fair Comparison Protocol

- **Identical Untouched Test Set:** `2,562` images (`test_manifest.csv`) across all 8 classes.
- **Zero Test-Set Leakage:** Checkpoints were selected strictly by validation Macro F1 (`val_manifest.csv` / stratified validation subset) and evaluated on `test_manifest.csv` only once.
- **8-Class Real-Image Verification (`resnet18`):** Verified predictions and probability sums (`~1.000000`) on real test images from all 8 classes (`basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`).
