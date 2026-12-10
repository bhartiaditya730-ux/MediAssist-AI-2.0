# Blood Cell Transfer Learning Guide (ResNet18 & EfficientNet-B0)

## 1. What is Transfer Learning?

Transfer learning reuses visual feature extractors pretrained on ImageNet (`1.2M+` images) and adapts them to 8-class blood-cell microscopy images:
1. Replace the final classification head (`fc` / `classifier`) with an 8-output layer + `Dropout(0.3)`.
2. Train the classification head with the convolutional backbone frozen (`Epoch 1`), then unfreeze the top semantic block (`layer4` in ResNet18; `features.7` in EfficientNet-B0) with a reduced learning rate (`0.25 * lr`) for fine-tuning.
3. Apply exact ImageNet channel normalization (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`) at `224×224` RGB.

## 2. Why ResNet18 and EfficientNet-B0?

- **ResNet18:** Residual skip connections ($y = F(x) + x$) prevent vanishing gradients during backpropagation.
- **EfficientNet-B0:** Compound scaling of depth, width, and resolution with mobile inverted bottleneck (`MBConv`) blocks achieves strong accuracy with compact parameter count (~5.3M params).
