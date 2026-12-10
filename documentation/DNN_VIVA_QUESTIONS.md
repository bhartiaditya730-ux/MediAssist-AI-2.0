# Task 15 – PyTorch Deep Neural Network Viva & Technical Q&A

1. **Why do we NOT apply `Softmax` before `nn.CrossEntropyLoss` in PyTorch?**  
   `nn.CrossEntropyLoss` internally combines `LogSoftmax` and `NLLLoss` using the log-sum-exp trick for numerical stability. Applying `Softmax` beforehand would apply log-softmax twice and degrade gradients.

2. **Why do we use `BCEWithLogitsLoss` instead of `Sigmoid + BCELoss`?**  
   `BCEWithLogitsLoss` fuses Sigmoid and Binary Cross-Entropy in log-space, avoiding numerical underflow/overflow when logits are very large or very small.

3. **How does your pipeline prevent data leakage on PIMA Diabetes and Heart Disease?**  
   First, biological zeros in PIMA (`Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, `BMI`) are masked to `NaN`. Second, the dataset is stratified-split into Train/Val/Test before any statistics are computed. Third, `SimpleImputer`, `StandardScaler`, and `OneHotEncoder` are fitted **only** on `X_train` and then applied to `X_val` and `X_test`.

4. **How does backpropagation work in PyTorch?**  
   PyTorch builds a dynamic computation graph during the forward pass. Calling `loss.backward()` traverses this graph in reverse via autograd to compute $\partial \mathcal{L} / \partial w$ for every parameter, and `optimizer.step()` updates weights using Adam's bias-corrected first and second moment estimates.

5. **How do you detect and control overfitting in your ANN?**  
   We monitor training vs. validation loss/accuracy curves and the generalization gap (`train_acc - test_acc`). Overfitting is controlled via `Dropout`, `BatchNorm1d`, L2 `weight_decay`, `ReduceLROnPlateau` LR scheduling, and validation-loss early stopping that restores `best_model.pt`.

6. **Why keep candidate PyTorch models in `experiments/user_projects/dnn_disease_prediction/` instead of `models/`?**  
   To preserve the 6 validated production disease pipelines, prevent unapproved model promotion, enforce per-user experiment ownership, and maintain strict governance separation.
