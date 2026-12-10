# Blood Cell Custom CNN Training Guide

## 1. Core Concepts

- **Convolution & Filters:** A 3×3 convolutional kernel slides over the input tensor to produce spatial feature maps highlighting edges, cell boundaries, and nuclear lobes.
- **Batch Normalization & ReLU:** Stabilizes activation distributions across mini-batches and introduces non-linearity.
- **Max Pooling & AdaptiveAvgPool2d:** Downsamples spatial dimensions to build translation invariance and reduce parameter count.
- **Data Augmentation (Training Only):** `RandomHorizontalFlip(0.5)`, `RandomRotation(10)`, and mild `ColorJitter(brightness=0.1, contrast=0.1)` simulate realistic microscopy orientation and illumination variations without distorting cell morphology.
- **Class Imbalance Handling:** Inverse-frequency class weights (`N / (8 * count_c)`) are passed to `nn.CrossEntropyLoss(weight=class_weights)`.

## 2. Reproducible Training Command

```powershell
.\venv\Scripts\python.exe -u "experiments\user_projects\advanced_blood_cell_classification\train_advanced_blood_cell.py"
```
