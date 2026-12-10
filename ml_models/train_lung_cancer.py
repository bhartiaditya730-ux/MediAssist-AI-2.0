"""
Experiment C: Lung Cancer Symptom Prediction (N=3,000)
Encodes survey features, evaluates models, and saves symptom feature mapping.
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
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix,
    classification_report, RocCurveDisplay, PrecisionRecallDisplay
)

RANDOM_STATE = 42
DATA_PATH = r"D:\python_ml_project\data\lungcancer.csv"
OUTPUT_DIR = r"D:\python_ml_project\ml_models\lung_cancer"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_and_preprocess_data():
    df = pd.read_csv(DATA_PATH)
    initial_shape = df.shape
    
    # Remove duplicate records
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"Duplicates removed: {initial_shape[0]} -> {df.shape[0]} ({initial_shape[0] - df.shape[0]} duplicates dropped)")
    
    # Verified feature semantics:
    # In this survey dataset: 1 = NO / Absent / Mild, 2 = YES / Present / Severe
    # We convert 1 -> 0 and 2 -> 1 for standard binary feature representation
    survey_symptom_cols = [
        'SMOKING', 'YELLOW_FINGERS', 'ANXIETY', 'PEER_PRESSURE',
        'CHRONIC_DISEASE', 'FATIGUE', 'ALLERGY', 'WHEEZING',
        'ALCOHOL_CONSUMING', 'COUGHING', 'SHORTNESS_OF_BREATH',
        'SWALLOWING_DIFFICULTY', 'CHEST_PAIN'
    ]
    for col in survey_symptom_cols:
        df[col] = df[col].apply(lambda x: 1 if x == 2 else 0)
        
    # Encode GENDER: M -> 1, F -> 0
    df['GENDER'] = df['GENDER'].apply(lambda x: 1 if str(x).strip().upper() == 'M' else 0)
    
    # Encode Target LUNG_CANCER: YES -> 1, NO -> 0
    y = df['LUNG_CANCER'].apply(lambda x: 1 if str(x).strip().upper() == 'YES' else 0)
    X = df.drop(columns=['LUNG_CANCER'])
    
    feature_names = list(X.columns)
    
    # 80/20 Stratified Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE, stratify=y
    )
    return X_train, X_test, y_train, y_test, feature_names, survey_symptom_cols


def build_preprocessor():
    # Scale AGE, pass binary 0/1 symptom flags through
    preprocessor = ColumnTransformer(transformers=[
        ('num', StandardScaler(), ['AGE']),
        ('passthrough', 'passthrough', [
            'GENDER', 'SMOKING', 'YELLOW_FINGERS', 'ANXIETY', 'PEER_PRESSURE',
            'CHRONIC_DISEASE', 'FATIGUE', 'ALLERGY', 'WHEEZING',
            'ALCOHOL_CONSUMING', 'COUGHING', 'SHORTNESS_OF_BREATH',
            'SWALLOWING_DIFFICULTY', 'CHEST_PAIN'
        ])
    ])
    return preprocessor


def train_and_evaluate():
    print("=== STARTING EXPERIMENT C: LUNG CANCER PREDICTION ===")
    X_train, X_test, y_train, y_test, feature_names, symptom_cols = load_and_preprocess_data()
    print(f"Dataset split: Train={X_train.shape[0]} rows, Test={X_test.shape[0]} rows")
    print(f"Target distribution in Train: {dict(y_train.value_counts())}")
    
    models = {
        'Baseline (Most Frequent)': DummyClassifier(strategy='most_frequent'),
        'Logistic Regression': LogisticRegression(random_state=RANDOM_STATE, max_iter=1000),
        'Decision Tree': DecisionTreeClassifier(max_depth=6, random_state=RANDOM_STATE),
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=8, random_state=RANDOM_STATE),
        'Naive Bayes': GaussianNB()
    }
    
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_scores = {}
    
    print("\n1. 5-Fold Cross-Validation on Training Data (Model Selection via F1):")
    for name, clf in models.items():
        pipe = Pipeline([
            ('preprocessor', build_preprocessor()),
            ('classifier', clf)
        ])
        scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring='f1')
        cv_scores[name] = {
            'mean_f1': float(np.mean(scores)),
            'std_f1': float(np.std(scores))
        }
        print(f"  - {name}: Mean F1 = {cv_scores[name]['mean_f1']:.4f} (+/- {cv_scores[name]['std_f1']:.4f})")
        
    non_baseline = {k: v for k, v in cv_scores.items() if 'Baseline' not in k}
    best_model_name = max(non_baseline, key=lambda k: non_baseline[k]['mean_f1'])
    print(f"\nBest Model selected via CV: {best_model_name}")
    
    # 2. Final Evaluation on Untouched Test Set
    test_results = {}
    fitted_pipelines = {}
    
    print("\n2. Final Evaluation on Untouched Test Set (20% Split):")
    for name, clf in models.items():
        pipe = Pipeline([
            ('preprocessor', build_preprocessor()),
            ('classifier', clf)
        ])
        pipe.fit(X_train, y_train)
        fitted_pipelines[name] = pipe
        
        y_pred = pipe.predict(X_test)
        
        if hasattr(pipe, "predict_proba"):
            y_proba = pipe.predict_proba(X_test)[:, 1]
            roc_auc = float(roc_auc_score(y_test, y_proba))
            pr_auc = float(average_precision_score(y_test, y_proba))
        else:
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
        print(f"  - {name:25s} | Acc: {acc:.4f} | Prec: {prec:.4f} | Rec: {rec:.4f} | F1: {f1:.4f} | ROC-AUC: {roc_auc:.4f} | PR-AUC: {pr_auc:.4f}")
        
    # 3. Save Artifacts for Best Model and Baseline
    best_pipe = fitted_pipelines[best_model_name]
    baseline_pipe = fitted_pipelines['Baseline (Most Frequent)']
    
    joblib.dump(best_pipe, os.path.join(OUTPUT_DIR, "model.joblib"))
    joblib.dump(baseline_pipe, os.path.join(OUTPUT_DIR, "baseline.joblib"))
    
    # Confusion Matrix Plot
    plt.figure(figsize=(6, 5))
    cm_best = np.array(test_results[best_model_name]['confusion_matrix'])
    sns.heatmap(cm_best, annot=True, fmt='d', cmap='Blues',
                xticklabels=['No Lung Cancer (0)', 'Lung Cancer (1)'],
                yticklabels=['No Lung Cancer (0)', 'Lung Cancer (1)'])
    plt.title(f"Confusion Matrix: {best_model_name}\n(Lung Cancer Dataset)")
    plt.ylabel('Actual Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "confusion_matrix.png"), dpi=200)
    plt.close()
    
    # ROC and PR Curves
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    RocCurveDisplay.from_estimator(best_pipe, X_test, y_test, ax=ax1, name=best_model_name)
    ax1.plot([0, 1], [0, 1], 'k--', label='Chance (AUC = 0.50)')
    ax1.set_title("ROC Curve (Lung Cancer)")
    ax1.legend()
    
    PrecisionRecallDisplay.from_estimator(best_pipe, X_test, y_test, ax=ax2, name=best_model_name)
    ax2.set_title("Precision-Recall Curve (Lung Cancer)")
    ax2.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "roc_pr_curve.png"), dpi=200)
    plt.close()
    
    # Save Classification Report
    best_pred = best_pipe.predict(X_test)
    report_text = classification_report(y_test, best_pred, target_names=['No Lung Cancer', 'Lung Cancer'])
    with open(os.path.join(OUTPUT_DIR, "classification_report.txt"), "w") as f:
        f.write(f"=== CLASSIFICATION REPORT: {best_model_name} (Lung Cancer Dataset) ===\n\n")
        f.write(report_text)
        
    # Feature Mapping for Future API Integration
    feature_mapping = {
        'feature_names': feature_names,
        'symptoms_mapping': {
            'Smoking': 'SMOKING',
            'Yellow fingers': 'YELLOW_FINGERS',
            'Anxiety': 'ANXIETY',
            'Peer pressure': 'PEER_PRESSURE',
            'Chronic disease': 'CHRONIC_DISEASE',
            'Fatigue': 'FATIGUE',
            'Allergy': 'ALLERGY',
            'Wheezing': 'WHEEZING',
            'Alcohol': 'ALCOHOL_CONSUMING',
            'Cough': 'COUGHING',
            'Shortness of breath': 'SHORTNESS_OF_BREATH',
            'Swallowing difficulty': 'SWALLOWING_DIFFICULTY',
            'Chest pain': 'CHEST_PAIN'
        },
        'encoding': {
            'GENDER': {'M': 1, 'F': 0},
            'symptoms': {'absent': 0, 'present': 1},
            'target': {0: 'No Lung Cancer', 1: 'Potential Lung Cancer Risk'}
        }
    }
    with open(os.path.join(OUTPUT_DIR, "feature_mapping.json"), "w") as f:
        json.dump(feature_mapping, f, indent=2)
        
    metadata = {
        'dataset': 'lungcancer.csv',
        'random_state': RANDOM_STATE,
        'features': feature_names,
        'best_model': best_model_name,
        'cv_training_scores': cv_scores,
        'test_evaluation': test_results
    }
    with open(os.path.join(OUTPUT_DIR, "metrics.json"), "w") as f:
        json.dump(metadata, f, indent=2)
        
    print(f"\nLung Cancer Experiment artifacts saved successfully to {OUTPUT_DIR}")
    return metadata


if __name__ == "__main__":
    train_and_evaluate()
