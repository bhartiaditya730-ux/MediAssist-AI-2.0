"""
Experiment D: Medical Insurance Charges Prediction (Regression)
Isolated strictly as a health expense regression task.
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

RANDOM_STATE = 42
DATA_PATH = r"D:\python_ml_project\data\medical_insurance.csv"
OUTPUT_DIR = r"D:\python_ml_project\ml_models\medical_insurance"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_and_preprocess_data():
    df = pd.read_csv(DATA_PATH)
    initial_shape = df.shape
    
    # Remove duplicate records
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"Duplicates removed: {initial_shape[0]} -> {df.shape[0]} ({initial_shape[0] - df.shape[0]} dropped)")
    
    X = df.drop(columns=['charges'])
    y = df['charges']
    
    numeric_cols = ['age', 'bmi', 'children']
    categorical_cols = ['sex', 'smoker', 'region']
    
    # 80/20 Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE
    )
    return X_train, X_test, y_train, y_test, numeric_cols, categorical_cols


def build_preprocessor(numeric_cols, categorical_cols):
    preprocessor = ColumnTransformer(transformers=[
        ('num', StandardScaler(), numeric_cols),
        ('cat', OneHotEncoder(drop='first', handle_unknown='ignore'), categorical_cols)
    ])
    return preprocessor


def train_and_evaluate():
    print("=== STARTING EXPERIMENT D: MEDICAL INSURANCE (REGRESSION) ===")
    X_train, X_test, y_train, y_test, num_cols, cat_cols = load_and_preprocess_data()
    print(f"Dataset split: Train={X_train.shape[0]} rows, Test={X_test.shape[0]} rows")
    
    models = {
        'Baseline (Mean Predictor)': DummyRegressor(strategy='mean'),
        'Linear Regression': LinearRegression(),
        'Ridge Regression': Ridge(alpha=1.0, random_state=RANDOM_STATE),
        'Random Forest Regressor': RandomForestRegressor(n_estimators=100, max_depth=6, random_state=RANDOM_STATE)
    }
    
    kf = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_scores = {}
    
    print("\n1. 5-Fold Cross-Validation on Training Data (Model Selection via R2):")
    for name, reg in models.items():
        pipe = Pipeline([
            ('preprocessor', build_preprocessor(num_cols, cat_cols)),
            ('regressor', reg)
        ])
        scores = cross_val_score(pipe, X_train, y_train, cv=kf, scoring='r2')
        cv_scores[name] = {
            'mean_r2': float(np.mean(scores)),
            'std_r2': float(np.std(scores))
        }
        print(f"  - {name}: Mean R2 = {cv_scores[name]['mean_r2']:.4f} (+/- {cv_scores[name]['std_r2']:.4f})")
        
    non_baseline = {k: v for k, v in cv_scores.items() if 'Baseline' not in k}
    best_model_name = max(non_baseline, key=lambda k: non_baseline[k]['mean_r2'])
    print(f"\nBest Model selected via CV: {best_model_name}")
    
    # 2. Final Evaluation on Untouched Test Set
    test_results = {}
    fitted_pipelines = {}
    
    print("\n2. Final Evaluation on Untouched Test Set (20% Split):")
    for name, reg in models.items():
        pipe = Pipeline([
            ('preprocessor', build_preprocessor(num_cols, cat_cols)),
            ('regressor', reg)
        ])
        pipe.fit(X_train, y_train)
        fitted_pipelines[name] = pipe
        
        y_pred = pipe.predict(X_test)
        
        mae = float(mean_absolute_error(y_test, y_pred))
        rmse = float(root_mean_squared_error(y_test, y_pred))
        r2 = float(r2_score(y_test, y_pred))
        
        test_results[name] = {
            'mae': mae,
            'rmse': rmse,
            'r2_score': r2
        }
        print(f"  - {name:28s} | MAE: ${mae:.2f} | RMSE: ${rmse:.2f} | R2: {r2:.4f}")
        
    # 3. Save Artifacts for Best Model and Baseline
    best_pipe = fitted_pipelines[best_model_name]
    baseline_pipe = fitted_pipelines['Baseline (Mean Predictor)']
    
    joblib.dump(best_pipe, os.path.join(OUTPUT_DIR, "model.joblib"))
    joblib.dump(baseline_pipe, os.path.join(OUTPUT_DIR, "baseline.joblib"))
    
    # Plot Actual vs Predicted
    best_pred = best_pipe.predict(X_test)
    plt.figure(figsize=(7, 6))
    plt.scatter(y_test, best_pred, alpha=0.6, color='teal', edgecolors='k')
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2, label='Perfect Prediction')
    plt.title(f"Actual vs Predicted Charges: {best_model_name}")
    plt.xlabel("Actual Charges ($)")
    plt.ylabel("Predicted Charges ($)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "actual_vs_predicted.png"), dpi=200)
    plt.close()
    
    # Residuals Plot
    residuals = y_test - best_pred
    plt.figure(figsize=(7, 5))
    sns.histplot(residuals, kde=True, color='purple')
    plt.axvline(0, color='red', linestyle='--')
    plt.title(f"Residuals Distribution: {best_model_name}")
    plt.xlabel("Prediction Error (Residuals in $)")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "residuals_plot.png"), dpi=200)
    plt.close()
    
    metadata = {
        'dataset': 'medical_insurance.csv',
        'type': 'Regression',
        'random_state': RANDOM_STATE,
        'numeric_features': num_cols,
        'categorical_features': cat_cols,
        'best_model': best_model_name,
        'cv_training_scores': cv_scores,
        'test_evaluation': test_results
    }
    with open(os.path.join(OUTPUT_DIR, "metrics.json"), "w") as f:
        json.dump(metadata, f, indent=2)
        
    print(f"\nMedical Insurance Experiment artifacts saved successfully to {OUTPUT_DIR}")
    return metadata


if __name__ == "__main__":
    train_and_evaluate()
