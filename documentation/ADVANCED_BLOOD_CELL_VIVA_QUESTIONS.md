# Task 19 – Advanced Blood Cell Classification Viva Questions (30 Q&As)

1. **What is a Convolutional Neural Network (CNN)?** A neural network using learnable spatial filters (convolutions) to extract hierarchical visual features directly from images.
2. **What is a convolution operation?** Sliding a small kernel (e.g., 3×3) across an image and computing dot products to detect local patterns like edges or granules.
3. **What is a feature map?** The 2D activation grid produced by applying one convolutional filter across the input.
4. **What is Max Pooling?** Downsampling a feature map by taking the maximum value in each local window (e.g., 2×2), reducing spatial size and adding local shift invariance.
5. **What is AdaptiveAvgPool2d?** Pooling each channel to a fixed output size (e.g., 1×1) regardless of input spatial dimensions.
6. **Why use Batch Normalization in CNNs?** It normalizes layer activations per mini-batch, stabilizing and accelerating convergence.
7. **Why use ReLU?** $\max(0, x)$ avoids saturation/vanishing gradients in positive regions and is computationally fast.
8. **What is Dropout?** Randomly zeroing a fraction of neurons during training to reduce co-adaptation and overfitting.
9. **What is Transfer Learning?** Reusing weights pretrained on a large source dataset (ImageNet) as initialization for a target task (blood cells).
10. **Why freeze the backbone before fine-tuning?** Randomly initialized classification heads produce large initial gradients that can destabilize pretrained convolutional filters if unfrozen immediately.
11. **What is ResNet and why do residual skip connections help?** ResNet adds identity shortcuts ($F(x) + x$) so gradients flow directly through deep layers without vanishing.
12. **What is EfficientNet?** A CNN family using compound scaling (balanced depth, width, resolution) and MBConv blocks for high accuracy per FLOP.
13. **Why normalize ResNet/EfficientNet inputs with ImageNet mean and std?** Pretrained weights expect pixel distributions matching their ImageNet pretraining statistics.
14. **Why apply Data Augmentation only to the training set?** Augmentation artificially expands training diversity; validation and test sets must remain deterministic for unbiased evaluation.
15. **What augmentations are safe for blood-cell microscopy?** Flips, mild rotations, and slight brightness/contrast jitter; extreme color shifts or cropping out the cell would alter diagnostic morphology.
16. **What is overfitting?** When a model memorizes training examples (high train accuracy, lower validation/test accuracy), measured by the generalization gap.
17. **What is class imbalance and how did we handle it?** Unequal class counts (`848` basophil vs `2,329` neutrophil); handled via inverse-frequency class weights in `CrossEntropyLoss`.
18. **Why use Macro F1 alongside Accuracy?** Accuracy can be dominated by majority classes (`neutrophil`, `eosinophil`), whereas Macro F1 weights all 8 classes equally.
19. **Why keep `test_manifest.csv` untouched until final evaluation?** Using test performance to tune hyperparameters or pick checkpoints causes data leakage and optimistic bias.
20. **How did you prevent duplicate image leakage?** Exact SHA-256 duplicates (`17` images) were removed prior to stratified 70/15/15 splitting.
21. **What is Grad-CAM?** Gradient-weighted Class Activation Mapping: uses gradients of the target class score w.r.t. the last conv layer to highlight influential image regions.
22. **Why choose the last convolutional layer for Grad-CAM?** It preserves spatial localization while encoding high-level semantic features.
23. **Why apply ReLU to the weighted Grad-CAM sum?** Only features with a *positive* influence on the target class score are retained.
24. **Why is Grad-CAM unavailable for the MLP baseline?** The MLP operates on a flat 278-dim summary vector with no 2D spatial convolutional feature maps.
25. **Does Grad-CAM prove biological causation?** No; it only visualizes which pixels/regions influenced the neural network's output.
26. **How does the PyTorch CNN differ from the Scikit-learn MLP baseline?** The MLP uses fixed handcrafted 64×64 color/gradient histograms, while CNNs learn end-to-end spatial filters from pixels.
27. **Why use `AdamW`?** Decouples weight decay from adaptive gradient updates for cleaner L2 regularization.
28. **What does `ReduceLROnPlateau` do?** Lowers the learning rate when validation macro F1 stops improving, helping fine convergence.
29. **Why isolate Task 19 artifacts in `experiments/user_projects/advanced_blood_cell_classification/`?** To preserve the existing MLP baseline (`candidate_model.joblib`) and production `models/`.
30. **Why is this system labeled an academic prototype?** It is trained on a public research dataset without clinical trials or regulatory approval, so it must not be used for medical diagnosis.
