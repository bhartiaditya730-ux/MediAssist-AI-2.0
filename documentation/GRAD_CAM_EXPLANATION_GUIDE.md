# Grad-CAM Visual Explanation Guide

## 1. How Grad-CAM Works (`blood_cell_gradcam_service.py`)

Gradient-weighted Class Activation Mapping (Grad-CAM) explains which spatial regions of an input image most influenced a CNN's prediction for class $c$:

1. Register forward and backward hooks on the final convolutional layer (`features[12]` for Custom CNN, `layer4[-1]` for ResNet18, `features[-1]` for EfficientNet-B0).
2. Compute class logit $y^c$ and backpropagate gradients $\frac{\partial y^c}{\partial A^k}$ to the feature maps $A^k$.
3. Global-average-pool the gradients to obtain channel importance weights $\alpha_k^c = \frac{1}{Z}\sum_i \sum_j \frac{\partial y^c}{\partial A_{ij}^k}$.
4. Compute $L_{\text{Grad-CAM}}^c = \text{ReLU}\!\left(\sum_k \alpha_k^c A^k\right)$, normalize to $[0, 1]$, resize to original image dimensions, and blend with the original image.

## 2. Interpretation & Limitations

Grad-CAM highlights regions that influenced the model's score; it **does not** prove biological causation or clinical correctness.
