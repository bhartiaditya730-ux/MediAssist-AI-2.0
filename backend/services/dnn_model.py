"""
Configurable PyTorch Feed-Forward Deep Neural Network (ANN) for Tabular Disease Prediction.
Supports binary classification (BCEWithLogitsLoss) and multiclass classification (CrossEntropyLoss).
"""

import random
from typing import List
import numpy as np
import torch
import torch.nn as nn


def set_reproducible_seed(seed: int = 42) -> None:
    """Set deterministic seeds for Python, NumPy, and PyTorch."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


class TabularDiseaseDNN(nn.Module):
    """
    Configurable Multi-Layer Perceptron (MLP) for structured clinical tabular data.
    Architecture per hidden block: Linear -> BatchNorm1d (optional) -> ReLU -> Dropout.
    Output layer emits raw logits (no Sigmoid/Softmax) for numerical stability with
    BCEWithLogitsLoss or CrossEntropyLoss.
    """

    def __init__(
        self,
        input_dim: int,
        hidden_layers: List[int],
        output_dim: int,
        dropout: float = 0.2,
        use_batch_norm: bool = True,
    ) -> None:
        super().__init__()
        if input_dim <= 0:
            raise ValueError("input_dim must be positive.")
        if not hidden_layers or any(h <= 0 for h in hidden_layers):
            raise ValueError("hidden_layers must be a non-empty list of positive integers.")
        if not (0.0 <= dropout < 0.9):
            raise ValueError("dropout must be in [0.0, 0.9).")
        if output_dim <= 0:
            raise ValueError("output_dim must be positive.")

        layers: List[nn.Module] = []
        in_features = input_dim
        for hidden_dim in hidden_layers:
            layers.append(nn.Linear(in_features, hidden_dim))
            if use_batch_norm:
                layers.append(nn.BatchNorm1d(hidden_dim))
            layers.append(nn.ReLU())
            if dropout > 0.0:
                layers.append(nn.Dropout(p=dropout))
            in_features = hidden_dim

        layers.append(nn.Linear(in_features, output_dim))
        self.network = nn.Sequential(*layers)
        self.input_dim = input_dim
        self.hidden_layers = list(hidden_layers)
        self.output_dim = output_dim
        self.dropout = dropout
        self.use_batch_norm = use_batch_norm

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.network(x)
