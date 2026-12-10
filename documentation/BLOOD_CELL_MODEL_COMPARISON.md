# Blood Cell Model Comparison (MLP Baseline vs. Custom CNN vs. ResNet18 vs. EfficientNet-B0)

All 4 models were evaluated on the exact same untouched `2,562`-image `test_manifest.csv` across the same 8 classes (`basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`) with zero duplicate leakage.

| Metric | `mlp_baseline` | `custom_cnn` | `resnet18` | `efficientnet_b0` |
| --- | ---: | ---: | ---: | ---: |
| Test Accuracy | `0.9075` | `0.8489` | `0.8571` | `0.7471` |
| Macro Precision | `0.8984` | `0.8355` | `0.8380` | `0.7313` |
| Macro Recall | `0.8985` | `0.8483` | `0.8391` | `0.7066` |
| Macro F1 | `0.8983` | `0.8302` | `0.8333` | `0.7015` |
| Weighted F1 | N/A | `0.8414` | `0.8591` | `0.7436` |
| OVR ROC-AUC | N/A | `0.9854` | `0.9866` | `0.9535` |
| Grad-CAM Support | No | Yes (`features[12]`) | Yes (`layer4[-1]`) | Yes (`features[-1]`) |

## Key Engineering Insights

1. **Why MLP Baseline Scored Higher Here:** The dataset images are `64×64` JPEGs, and the 278-dim handcrafted RGB/HSV histogram + gradient features match stain color and granule density directly on full `11,952` training images (`26.17s`), whereas `ResNet18` and `EfficientNet-B0` were limited to `2` CPU epochs on a `3,200`-image subset (`~5.7–7.2 min` per model).
2. **Why ResNet18 Outperformed EfficientNet-B0:** With `2` CPU epochs and `layer4.` unfrozen in Epoch 2, `ResNet18`'s residual blocks adapted much faster (`0.8547` val F1) than `EfficientNet-B0`'s depthwise separable `MBConv` blocks (`0.7045` val F1).
3. **Value of PyTorch CNNs + Grad-CAM:** Unlike the MLP, `Custom CNN`, `ResNet18`, and `EfficientNet-B0` provide spatial Grad-CAM heatmaps highlighting cell regions influencing the prediction.
