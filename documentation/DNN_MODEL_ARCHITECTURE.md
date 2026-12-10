# PyTorch Deep Neural Network – Model Architecture Reference

**Module:** `backend/services/dnn_model.py` (`TabularDiseaseDNN`)  
**Framework:** PyTorch (`2.15.0+cpu`)

---

## 1. Feed-Forward Architecture (`TabularDiseaseDNN`)

For an input feature vector $x \in \mathbb{R}^{d_{\text{in}}}$ produced by the training-fitted `ColumnTransformer`, each hidden layer $l \in \{1, \dots, L\}$ applies:

$$\text{Linear}(d_{l-1} \to d_l) \;\longrightarrow\; \text{BatchNorm1d}(d_l) \;\longrightarrow\; \text{ReLU} \;\longrightarrow\; \text{Dropout}(p)$$

The final output layer is a linear projection $\text{Linear}(d_L \to d_{\text{out}})$ emitting **raw logits** $z$:
- **Binary Classification:** $d_{\text{out}} = 1$, trained with `nn.BCEWithLogitsLoss()` (which fuses Sigmoid + Binary Cross-Entropy for numerical stability).
- **Multiclass Classification:** $d_{\text{out}} = K$, trained with `nn.CrossEntropyLoss()` (which fuses LogSoftmax + NLLLoss; Softmax is never applied before `CrossEntropyLoss`).

---

## 2. Core Deep Learning Mechanics

1. **Forward Propagation:** Input tensors flow sequentially through `Linear -> BatchNorm1d -> ReLU -> Dropout -> ... -> Linear` to produce logits $z$.
2. **Activation Function (`ReLU`):** $\text{ReLU}(u) = \max(0, u)$ mitigates vanishing gradients compared to saturating Sigmoid/Tanh hidden activations and introduces non-linear decision boundaries.
3. **Backpropagation (PyTorch Autograd):** Calling `loss.backward()` computes exact gradients $\nabla_\theta \mathcal{L}$ across all affine weights, biases, and BatchNorm scale/shift parameters via reverse-mode automatic differentiation.
4. **Adam Optimizer:** Combines momentum (first moment $m_t$) and adaptive per-parameter learning-rate scaling (second moment $v_t$) with optional L2 `weight_decay`.
5. **Regularization & Generalization Control:**
   - **Dropout ($p$):** Randomly zeroes hidden activations during `model.train()` to prevent co-adaptation of neurons (disabled automatically during `model.eval()`).
   - **Batch Normalization:** Normalizes mini-batch pre-activations to stabilize gradient flow.
   - **L2 Weight Decay:** Penalizes large weights in the optimizer update.
   - **Early Stopping & LR Scheduling:** `ReduceLROnPlateau` halves the learning rate when validation loss plateaus, and early stopping halts training and restores the lowest-validation-loss checkpoint (`best_model.pt`).
