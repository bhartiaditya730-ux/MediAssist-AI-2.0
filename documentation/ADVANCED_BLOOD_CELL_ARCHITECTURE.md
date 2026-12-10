# Advanced Blood Cell Classification Architecture

## 1. Isolated Candidate Pipeline

All Task 19 models are strictly isolated under `experiments/user_projects/advanced_blood_cell_classification/`, leaving `experiments/user_projects/blood_cell_classification/candidate_model.joblib` (existing MLP baseline) and `models/` (6 tabular production models) untouched.

```
Uploaded RGB Image (.jpg / .jpeg / .png / .bmp, <= 10 MB)
   ↓
validate_and_open_image() (Extension + Size + PIL Verify + RGB Convert)
   ├── mlp_baseline  -> 64x64 handcrafted 278-dim RGB/HSV/gradient features -> Scikit-learn MLP
   ├── custom_cnn    -> 128x128 normalized RGB -> 4-Block PyTorch CNN (Conv+BN+ReLU+MaxPool+Dropout)
   ├── resnet18      -> 224x224 ImageNet-normalized RGB -> ResNet18 + Dropout + Linear(512, 8)
   └── efficientnet_b0 -> 224x224 ImageNet-normalized RGB -> EfficientNet-B0 + Dropout + Linear(1280, 8)
   ↓
8-Class Softmax Probabilities + Optional Grad-CAM Heatmap & Overlay
```

## 2. Why Convolutional Neural Networks?

Unlike the MLP baseline, which relies on manually engineered 278-dimensional color/gradient summaries, a **Convolutional Neural Network (CNN)** learns hierarchical spatial filters directly from pixel grids: early layers capture edges and staining textures, while deeper layers capture nucleus-to-cytoplasm morphology and granules.
