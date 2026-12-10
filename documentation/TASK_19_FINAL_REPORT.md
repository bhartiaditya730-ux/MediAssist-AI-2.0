# Task 19 – Final Report (MediAssist AI – Advanced Blood Cell Classification)

See [TASK_19_FINAL_ACCEPTANCE_REPORT.md](file:///D:/python_ml_project/documentation/TASK_19_FINAL_ACCEPTANCE_REPORT.md), [TASK_19_MODEL_EVALUATION_REPORT.md](file:///D:/python_ml_project/documentation/TASK_19_MODEL_EVALUATION_REPORT.md), [BLOOD_CELL_MODEL_COMPARISON.md](file:///D:/python_ml_project/documentation/BLOOD_CELL_MODEL_COMPARISON.md), and [ADVANCED_BLOOD_CELL_MODEL_CARD.md](file:///D:/python_ml_project/documentation/ADVANCED_BLOOD_CELL_MODEL_CARD.md).

## Summary

- **Selected Deep-Learning Candidate:** `resnet18` (`val_macro_f1=0.8547`, `test_acc=0.8571`, `test_macro_f1=0.8333`, `roc_auc_ovr=0.9866` on `2,562` untouched test images).
- **Preserved Baselines:** Original `candidate_model.joblib` (`mlp_baseline`: `0.9075` acc, `0.8983` macro F1) and all 6 production disease models in `models/` remain untouched.
- **Grad-CAM:** Verified on `custom_cnn`, `resnet18`, and `efficientnet_b0`; rejected cleanly (`422`) on `mlp_baseline`.
- **Academic Prototype Notice:** Not clinically validated and not a cancer diagnosis tool.
