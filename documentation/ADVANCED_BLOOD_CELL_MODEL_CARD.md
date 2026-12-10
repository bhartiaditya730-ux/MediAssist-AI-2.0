# Model Card – ResNet18 Blood Cell Classifier (Candidate Isolated)

- **Model ID:** `resnet18` (`experiments/user_projects/advanced_blood_cell_classification/checkpoints/resnet18/best_model.pt`)
- **Architecture:** `torchvision.models.resnet18` (ImageNet-pretrained backbone + `Dropout(0.3)` + `Linear(512, 8)`)
- **Classes (8):** `basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`
- **Training Data:** `3,200` stratified training images (`400`/class from `train_manifest.csv`), `800` validation images (`100`/class from `val_manifest.csv`), `2` epochs on CPU (`339.42s`), `CrossEntropyLoss` with inverse-frequency class weights.
- **Untouched Test Metrics (`n = 2,562`):** Accuracy `0.8571`, Macro Precision `0.8380`, Macro Recall `0.8391`, Macro F1 `0.8333`, Weighted F1 `0.8591`, OVR ROC-AUC `0.9866`.
- **Explainability:** Grad-CAM via `layer4[-1]` (`backend/services/blood_cell_gradcam_service.py`).
- **Intended Use & Limitations:** Academic prototype for educational and research demonstration only. Not clinically validated and not a cancer diagnosis tool.
