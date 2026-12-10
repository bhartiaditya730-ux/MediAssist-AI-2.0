"""Shared scikit-learn Pipeline transformers for MediAssist AI."""

from typing import List, Optional

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

PIMA_FEATURES: List[str] = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]


class ZeroToNaNTransformer(BaseEstimator, TransformerMixin):
    """Mask biologically impossible zeros as NaN inside a scikit-learn Pipeline."""

    def __init__(self, zero_cols: List[str], feature_names: Optional[List[str]] = None):
        self.zero_cols = zero_cols
        self.feature_names = feature_names

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        cols = self.feature_names or PIMA_FEATURES
        df = X.copy() if isinstance(X, pd.DataFrame) else pd.DataFrame(X, columns=cols)
        for col in self.zero_cols:
            if col in df.columns:
                df[col] = df[col].replace(0, np.nan)
        return df
