"""
Experiment A: PIMA Indian Diabetes Prediction
Trains and evaluates models with rigorous data leakage prevention.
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

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix,
    classification_report, RocCurveDisplay, PrecisionRecallDisplay
)

RANDOM_STATE = 42
DATA_PATH = r"D:\python_ml_project\data\diabetes.csv"
OUTPUT_DIR = r"D:\python_ml_project\ml_models\diabetes_pima"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_and_preprocess_data():
    df = pd.read_csv(DATA_PATH)
    
    # Biological columns where 0 indicates missing/unrecorded measurement
    zero_as_nan_cols = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']
    for col in zero_as_nan_cols:
        df[col] = df[col].replace(0, np.nan)
        
    X = df.drop(columns=['Outcome'])
    y = df['Outcome']
    
    # 80/20 Stratified Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE, stratify=y
    )
    return X_train, X_test, y_train, y_test, list(X.columns), zero_as_nan_cols


def build_preprocessor(feature_cols, zero_as_nan_cols):
    non_imputed_cols = [c for c in feature_cols if c not in zero_as_nan_cols]
    
    # For columns with missing zeros: Median Imputation + Standardization
    imputed_transformer = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    
    # For columns without missing zeros (e.g., Pregnancies, Age): Passthrough + Standardization
    direct_transformer = Pipeline([
        ('scaler', StandardScaler())
    ])
    
    preprocessor = ColumnTransformer(transformers=[
        ('imputed', imputed_transformer, zero_as_nan_cols),
        ('direct', direct_transformer, non_imputed_cols)
    ])
    return preprocessor


def train_and_evaluate():
    print("=== STARTING EXPERIMENT A: PIMA DIABETES ===")
    X_train, X_test, y_train, y_test, feature_cols, zero_cols = load_and_preprocess_data()
    print(f"Dataset split: Train={X_train.shape[0]} rows, Test={X_test.shape[0]} rows")
    
    models = {
        'Baseline (Most Frequent)': DummyClassifier(strategy='most_frequent'),
        'Logistic Regression': LogisticRegression(random_state=RANDOM_STATE, max_iter=1000),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE),
        'Support Vector Machine': SVC(probability=True, random_state=RANDOM_STATE),
        'Gradient Boosting': GradientBoostingClassifier(random_state=RANDOM_STATE)
    }
    
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_scores = {}
    
    print("\n1. 5-Fold Cross-Validation on Training Data (Model Selection):")
    for name, clf in models.items():
        pipe = Pipeline([
            ('preprocessor', build_preprocessor(feature_cols, zero_cols)),
            ('classifier', clf)
        ])
        scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring='f1')
        cv_scores[name] = {
            'mean_f1': float(np.mean(scores)),
            'std_f1': float(np.std(scores))
        }
        print(f"  - {name}: Mean F1 = {cv_scores[name]['mean_f1']:.4f} (+/- {cv_scores[name]['std_f1']:.4f})")
    
    # Identify best candidate based on training CV F1-score
    non_baseline_models = {k: v for k, v in cv_scores.items() if 'Baseline' not in k}
    best_model_name = max(non_baseline_models, key=lambda k: non_baseline_models[k]['mean_f1'])
    print(f"\nBest Model selected via CV: {best_model_name}")
    
    # 2. Final Evaluation on Untouched Test Set for all models
    test_results = {}
    fitted_pipelines = {}
    
    print("\n2. Final Evaluation on Untouched Test Set (20% Split):")
    for name, clf in models.items():
        pipe = Pipeline([
            ('preprocessor', build_preprocessor(feature_cols, zero_cols)),
            ('classifier', clf)
        ])
        pipe.fit(X_train, y_train)
        fitted_pipelines[name] = pipe
        
        y_pred = pipe.predict(X_test)
        
        # Probabilities if available
        if hasattr(pipe, "predict_proba"):
            y_proba = pipe.predict_proba(X_test)[:, 1]
            roc_auc = float(roc_auc_score(y_test, y_proba))
            pr_auc = float(average_precision_score(y_test, y_proba))
        else:
            y_proba = None
            roc_auc = 0.5
            pr_auc = float(np.mean(y_test))
            
        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
        cm = confusion_matrix(y_test, y_pred).tolist()
        
        test_results[name] = {
            'accuracy': acc,
            'precision': prec,
            'recall': rec,
            'f1_score': f1,
            'roc_auc': roc_auc,
            'pr_auc': pr_auc,
            'confusion_matrix': cm
        }
        print(f"  - {name:25s} | Acc: {acc:.4f} | Prec: {prec:.4f} | Rec: {rec:.4f} | F1: {f1:.4f} | ROC-AUC: {roc_auc:.4f}")
    
    # 3. Save Artifacts for Best Model and Baseline
    best_pipe = fitted_pipelines[best_model_name]
    baseline_pipe = fitted_pipelines['Baseline (Most Frequent)']
    
    joblib.dump(best_pipe, os.path.join(OUTPUT_DIR, "model.joblib"))
    joblib.dump(baseline_pipe, os.path.join(OUTPUT_DIR, "baseline.joblib"))
    
    # Confusion Matrix Plot
    plt.figure(figsize=(6, 5))
    cm_best = np.array(test_results[best_model_name]['confusion_matrix'])
    sns.heatmap(cm_best, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Non-Diabetic (0)', 'Diabetic (1)'],
                yticklabels=['Non-Diabetic (0)', 'Diabetic (1)'])
    plt.title(f"Confusion Matrix: {best_model_name} (PIMA)")
    plt.ylabel('Actual Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "confusion_matrix.png"), dpi=200)
    plt.close()
    
    # ROC and PR Curves for Best Model
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    RocCurveDisplay.from_estimator(best_pipe, X_test, y_test, ax=ax1, name=best_model_name)
    ax1.plot([0, 1], [0, 1], 'k--', label='Chance (AUC = 0.50)')
    ax1.set_title("ROC Curve (PIMA)")
    ax1.legend()
    
    PrecisionRecallDisplay.from_estimator(best_pipe, X_test, y_test, ax=ax2, name=best_model_name)
    ax2.set_title("Precision-Recall Curve (PIMA)")
    ax2.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "roc_pr_curve.png"), dpi=200)
    plt.close()
    
    # Save Classification Report
    best_pred = best_pipe.predict(X_test)
    report_text = classification_report(y_test, best_pred, target_names=['Non-Diabetic', 'Diabetic'])
    with open(os.path.join(OUTPUT_DIR, "classification_report.txt"), "w") as f:
        f.write(f"=== CLASSIFICATION REPORT: {best_model_name} (PIMA Diabetes) ===\n\n")
        f.write(report_text)
        
    # Save Metrics JSON
    metadata = {
        'dataset': 'diabetes.csv (PIMA)',
        'random_state': RANDOM_STATE,
        'features': feature_cols,
        'zero_imputed_features': zero_cols,
        'best_model': best_model_name,
        'cv_training_scores': cv_scores,
        'test_evaluation': test_results
    }
    with open(os.path.join(OUTPUT_DIR, "metrics.json"), "w") as f:
        json.dump(metadata, f, indent=2)
        
    print(f"\nPIMA Experiment artifacts saved successfully to {OUTPUT_DIR}")
    return metadata


if __name__ == "__main__":
    train_and_evaluate()
