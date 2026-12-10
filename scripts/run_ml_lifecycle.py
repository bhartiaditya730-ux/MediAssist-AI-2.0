"""
Complete ML Lifecycle Pipeline (Parts 4, 5, 6, 7 & 8)
- Leak-free preprocessing with Pipeline & ColumnTransformer
- Stratified 80/20 train/test splits (RANDOM_STATE = 42)
- 5-Fold Stratified Cross-Validation for model selection
- Comprehensive evaluation: Accuracy, Precision, Recall/Sensitivity, Specificity,
  F1, ROC-AUC, PR-AUC, Brier Score, Confusion Matrix
- Saves processed CSVs in data/processed/, engineered features in data/features/,
  evaluation charts in reports/figures/, and serialized models + metadata +
  models/model_registry.json in models/.
"""

import os
import json
import datetime
import joblib
import numpy as np
import pandas as pd
import sklearn
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix,
    classification_report, brier_score_loss, roc_curve, precision_recall_curve
)

sns.set_theme(style="whitegrid")

RANDOM_STATE = 42
RAW_DIR = r"D:\python_ml_project\data\raw"
PROC_DIR = r"D:\python_ml_project\data\processed"
FEAT_DIR = r"D:\python_ml_project\data\features"
MODELS_DIR = r"D:\python_ml_project\models"
FIG_DIR = r"D:\python_ml_project\reports\figures"

for d in [PROC_DIR, FEAT_DIR, MODELS_DIR, FIG_DIR]:
    os.makedirs(d, exist_ok=True)


def compute_metrics(y_true, y_pred, y_prob):
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall_sensitivity": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "specificity": round(float(specificity), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "pr_auc": round(float(average_precision_score(y_true, y_prob)), 4),
        "brier_score": round(float(brier_score_loss(y_true, y_prob)), 4),
        "confusion_matrix": cm.tolist(),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
    }


def save_eval_plots(task_key: str, title: str, best_name: str, y_test, y_pred, y_prob, test_results: dict):
    # 1. Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax)
    ax.set_title(f"{title} — Confusion Matrix ({best_name})")
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, f"{task_key}_confusion_matrix.png"), dpi=130)
    plt.close(fig)

    # 2. ROC & PR Curves
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    prec, rec, _ = precision_recall_curve(y_test, y_prob)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].plot(fpr, tpr, lw=2, label=f"ROC-AUC = {roc_auc_score(y_test, y_prob):.3f}")
    axes[0].plot([0, 1], [0, 1], "k--", lw=1)
    axes[0].set_title(f"{title} — ROC Curve")
    axes[0].set_xlabel("False Positive Rate")
    axes[0].set_ylabel("True Positive Rate")
    axes[0].legend()

    axes[1].plot(rec, prec, lw=2, color="darkorange", label=f"PR-AUC = {average_precision_score(y_test, y_prob):.3f}")
    axes[1].set_title(f"{title} — Precision-Recall Curve")
    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, f"{task_key}_roc_pr.png"), dpi=130)
    plt.close(fig)

    # 3. Model Comparison Bar Chart
    names = list(test_results.keys())
    f1s = [test_results[n]["f1_score"] for n in names]
    aucs = [test_results[n]["roc_auc"] for n in names]
    x = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.bar(x - 0.18, f1s, width=0.35, label="Test F1-Score")
    ax.bar(x + 0.18, aucs, width=0.35, label="Test ROC-AUC")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=20, ha="right")
    ax.set_ylim(0, 1.08)
    ax.set_title(f"{title} — Model Comparison")
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, f"{task_key}_model_comparison.png"), dpi=130)
    plt.close(fig)


def evaluate_candidates(X, y, preprocessor, candidates: dict, task_dir: str, task_key: str,
                        title: str, dataset_name: str, feature_names: list, target_mapping: dict,
                        notes: str = ""):
    os.makedirs(task_dir, exist_ok=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE, stratify=y
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    cv_scores = {}
    test_results = {}
    train_scores = {}
    fitted_pipes = {}

    for name, clf in candidates.items():
        pipe = Pipeline([("preprocessor", preprocessor), ("classifier", clf)])
        cv_f1 = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1")
        cv_f1_macro = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1_macro")
        cv_bal_acc = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="balanced_accuracy")
        cv_auc = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="roc_auc")
        cv_scores[name] = {
            "cv_f1_mean": round(float(cv_f1.mean()), 4),
            "cv_f1_std": round(float(cv_f1.std()), 4),
            "cv_f1_macro_mean": round(float(cv_f1_macro.mean()), 4),
            "cv_balanced_acc_mean": round(float(cv_bal_acc.mean()), 4),
            "cv_roc_auc_mean": round(float(cv_auc.mean()), 4),
        }
        pipe.fit(X_train, y_train)
        fitted_pipes[name] = pipe

        y_tr_pred = pipe.predict(X_train)
        train_scores[name] = {
            "train_accuracy": round(float(accuracy_score(y_train, y_tr_pred)), 4),
            "train_f1": round(float(f1_score(y_train, y_tr_pred, zero_division=0)), 4),
        }

        y_pred = pipe.predict(X_test)
        y_prob = pipe.predict_proba(X_test)[:, 1]
        test_results[name] = compute_metrics(y_test, y_pred, y_prob)

    # Select best non-baseline model by CV Macro-F1 (respects both majority & minority classes), tie-break by CV ROC-AUC
    non_base = [n for n in candidates if "Baseline" not in n]
    best_name = max(non_base, key=lambda n: (cv_scores[n]["cv_f1_macro_mean"], cv_scores[n]["cv_roc_auc_mean"]))
    best_pipe = fitted_pipes[best_name]

    y_best_pred = best_pipe.predict(X_test)
    y_best_prob = best_pipe.predict_proba(X_test)[:, 1]
    save_eval_plots(task_key, title, best_name, y_test, y_best_pred, y_best_prob, test_results)

    # Save model & baseline
    model_path = os.path.join(task_dir, "model.joblib")
    joblib.dump(best_pipe, model_path)
    if "Baseline (Dummy)" in fitted_pipes:
        joblib.dump(fitted_pipes["Baseline (Dummy)"], os.path.join(task_dir, "baseline.joblib"))

    # Classification report text
    cls_rep = classification_report(y_test, y_best_pred, target_names=[target_mapping["0"], target_mapping["1"]])
    with open(os.path.join(task_dir, "classification_report.txt"), "w", encoding="utf-8") as f:
        f.write(f"=== {title}: {best_name} ===\n\n{cls_rep}")

    metadata = {
        "task_key": task_key,
        "title": title,
        "dataset_name": dataset_name,
        "dataset_version": "2026-11-25",
        "model_name": best_name,
        "model_version": "2.0.0",
        "training_timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "random_state": RANDOM_STATE,
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "feature_names": feature_names,
        "feature_order": feature_names,
        "target_mapping": target_mapping,
        "preprocessing_config": "ColumnTransformer(SimpleImputer+StandardScaler) inside Pipeline",
        "cv_scores": cv_scores,
        "train_scores": train_scores,
        "test_results": test_results,
        "best_test_metrics": test_results[best_name],
        "dependency_versions": {
            "python": f"{os.sys.version_info.major}.{os.sys.version_info.minor}.{os.sys.version_info.micro}",
            "scikit_learn": sklearn.__version__,
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "joblib": joblib.__version__,
        },
        "notes": notes,
        "status": "active",
    }
    with open(os.path.join(task_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"[{task_key}] Best={best_name} | CV F1={cv_scores[best_name]['cv_f1_mean']} | "
          f"Test Acc={test_results[best_name]['accuracy']} | Recall={test_results[best_name]['recall_sensitivity']} | "
          f"Spec={test_results[best_name]['specificity']} | AUC={test_results[best_name]['roc_auc']}")
    return metadata


# ==============================================================================
# TASK A: HEART DISEASE (CLEVELAND vs COMBINED COMPARISON)
# ==============================================================================
def run_heart_disease():
    # 1. Cleveland (303 rows)
    df_clev = pd.read_csv(os.path.join(RAW_DIR, "heart_disease_cleveland.csv"))
    df_clev.to_csv(os.path.join(PROC_DIR, "heart_cleveland_clean.csv"), index=False)

    # 2. Combined (920 rows -> 918 after removing 2 duplicates; mask chol==0 & trestbps==0 as NaN)
    df_comb = pd.read_csv(os.path.join(RAW_DIR, "heart_disease_combined.csv")).drop_duplicates().reset_index(drop=True)
    df_comb.loc[df_comb["chol"] == 0, "chol"] = np.nan
    df_comb.loc[df_comb["trestbps"] == 0, "trestbps"] = np.nan
    df_comb_features = df_comb.drop(columns=["source"])
    df_comb_features.to_csv(os.path.join(PROC_DIR, "heart_combined_clean.csv"), index=False)

    feature_cols = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal"]

    def make_heart_candidates(balanced=False):
        cw = "balanced" if balanced else None
        return {
            "Baseline (Dummy)": DummyClassifier(strategy="most_frequent"),
            "Logistic Regression": LogisticRegression(max_iter=1000, class_weight=cw, random_state=RANDOM_STATE),
            "Decision Tree": DecisionTreeClassifier(max_depth=5, class_weight=cw, random_state=RANDOM_STATE),
            "Random Forest": RandomForestClassifier(n_estimators=150, max_depth=8, class_weight=cw, random_state=RANDOM_STATE),
            "KNN (k=7)": KNeighborsClassifier(n_neighbors=7),
            "SVM (RBF)": CalibratedClassifierCV(SVC(kernel="rbf", class_weight=cw, random_state=RANDOM_STATE), cv=3),
            "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, max_depth=3, random_state=RANDOM_STATE),
        }

    prep = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), feature_cols)
    ])

    meta_clev = evaluate_candidates(
        df_clev[feature_cols], df_clev["target"], prep, make_heart_candidates(),
        os.path.join(MODELS_DIR, "heart_disease_cleveland"), "heart_cleveland",
        "Heart Disease (Cleveland Cohort)", "heart_disease_cleveland.csv",
        feature_cols, {"0": "No Heart Disease", "1": "Heart Disease Risk"},
        "Clean 303-patient Cleveland cohort with only 6 missing values."
    )

    meta_comb = evaluate_candidates(
        df_comb_features[feature_cols], df_comb_features["target"], prep, make_heart_candidates(),
        os.path.join(MODELS_DIR, "heart_disease"), "heart_disease",
        "Heart Disease (Combined Multi-Cohort)", "heart_disease_combined.csv",
        feature_cols, {"0": "No Heart Disease", "1": "Heart Disease Risk"},
        "918 unique patients across Cleveland/Hungarian/VA/Switzerland; chol=0 & trestbps=0 masked to NaN and median-imputed inside training folds. Cleveland comparison stored in models/heart_disease_cleveland/."
    )
    return meta_comb, meta_clev


# ==============================================================================
# TASK B: PIMA DIABETES (LEAKAGE-FREE REBUILD)
# ==============================================================================
def run_pima_diabetes():
    df = pd.read_csv(os.path.join(RAW_DIR, "diabetes.csv"))
    zero_cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    df_clean = df.copy()
    for c in zero_cols:
        df_clean.loc[df_clean[c] == 0, c] = np.nan
    df_clean.to_csv(os.path.join(PROC_DIR, "pima_diabetes_clean.csv"), index=False)

    feature_cols = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]
    prep = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), feature_cols)
    ])
    candidates = {
        "Baseline (Dummy)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
        "Decision Tree": DecisionTreeClassifier(max_depth=4, random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(n_estimators=150, max_depth=6, random_state=RANDOM_STATE),
        "SVM (RBF)": CalibratedClassifierCV(SVC(kernel="rbf", random_state=RANDOM_STATE), cv=3),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=RANDOM_STATE),
    }
    return evaluate_candidates(
        df_clean[feature_cols], df_clean["Outcome"], prep, candidates,
        os.path.join(MODELS_DIR, "diabetes_pima"), "diabetes_pima",
        "PIMA Diabetes Screening", "diabetes.csv",
        feature_cols, {"0": "Low Diabetes Risk", "1": "Diabetes Risk"},
        "Rebuilt from pima-indians-diabetes.ipynb WITHOUT target-grouped full-dataset imputation leakage. Invalid zeros masked as NaN and median-imputed inside training folds."
    )


# ==============================================================================
# TASK C: LIVER DISEASE (ILPD WITH HEADER-SHIFT CORRECTION)
# ==============================================================================
def run_ilpd_liver():
    df_raw = pd.read_csv(os.path.join(RAW_DIR, "Indian Liver Patient Dataset (ILPD).csv"))
    # Correct the verified header-shift defect!
    df_clean = df_raw.rename(columns={
        "tot_proteins": "alkphos",
        "albumin": "sgpt",
        "ag_ratio": "sgot",
        "sgpt": "tot_proteins",
        "sgot": "albumin",
        "alkphos": "ag_ratio",
    }).drop_duplicates().reset_index(drop=True)

    # Encode gender cleanly: Male -> 1, Female -> 0
    df_clean["gender"] = df_clean["gender"].apply(lambda x: 1 if str(x).strip().lower() == "male" else 0)
    # Target: 1 = Liver Patient -> 1, 2 = Non-Patient -> 0
    df_clean["target"] = df_clean["is_patient"].apply(lambda x: 1 if int(x) == 1 else 0)
    df_clean.to_csv(os.path.join(PROC_DIR, "ilpd_liver_clean.csv"), index=False)

    feature_cols = [
        "age", "gender", "tot_bilirubin", "direct_bilirubin",
        "alkphos", "sgpt", "sgot", "tot_proteins", "albumin", "ag_ratio"
    ]
    prep = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), feature_cols)
    ])
    candidates = {
        "Baseline (Dummy)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression (Balanced)": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE),
        "Decision Tree (Balanced)": DecisionTreeClassifier(max_depth=5, class_weight="balanced", random_state=RANDOM_STATE),
        "Random Forest (Balanced)": RandomForestClassifier(n_estimators=150, max_depth=7, class_weight="balanced", random_state=RANDOM_STATE),
        "SVM (Balanced)": CalibratedClassifierCV(SVC(kernel="rbf", class_weight="balanced", random_state=RANDOM_STATE), cv=3),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=RANDOM_STATE),
    }
    return evaluate_candidates(
        df_clean[feature_cols], df_clean["target"], prep, candidates,
        os.path.join(MODELS_DIR, "liver_disease"), "liver_disease",
        "Liver Disease (ILPD)", "Indian Liver Patient Dataset (ILPD).csv",
        feature_cols, {"0": "Non-Liver Patient", "1": "Liver Disease Risk"},
        "Corrected header-shift in CSV columns 5-10 (alkphos/sgpt/sgot/tot_proteins/albumin/ag_ratio); removed 13 duplicates; balanced class weights applied for minority class."
    )


# ==============================================================================
# TASK D: CHRONIC KIDNEY DISEASE (new_model.csv)
# ==============================================================================
def run_kidney_ckd():
    df = pd.read_csv(os.path.join(RAW_DIR, "new_model.csv"))
    df_clean = df.copy()
    # Fix pre-imputed mean artifact in binary Htn (0.37 -> 0)
    df_clean["Htn"] = df_clean["Htn"].apply(lambda x: 1 if float(x) >= 0.5 else 0)
    df_clean.to_csv(os.path.join(PROC_DIR, "kidney_ckd_clean.csv"), index=False)

    feature_cols = ["Bp", "Sg", "Al", "Su", "Rbc", "Bu", "Sc", "Sod", "Pot", "Hemo", "Wbcc", "Rbcc", "Htn"]
    prep = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), feature_cols)
    ])
    candidates = {
        "Baseline (Dummy)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(n_estimators=150, max_depth=7, random_state=RANDOM_STATE),
        "KNN (k=5)": KNeighborsClassifier(n_neighbors=5),
        "SVM (RBF)": CalibratedClassifierCV(SVC(kernel="rbf", random_state=RANDOM_STATE), cv=3),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, max_depth=3, random_state=RANDOM_STATE),
    }
    return evaluate_candidates(
        df_clean[feature_cols], df_clean["Class"], prep, candidates,
        os.path.join(MODELS_DIR, "kidney_disease"), "kidney_disease",
        "Chronic Kidney Disease (CKD)", "new_model.csv",
        feature_cols, {"0": "Low CKD Risk", "1": "Chronic Kidney Disease Risk"},
        "CAVEAT: Source file new_model.csv was pre-imputed with global dataset means prior to release (e.g., Sod=137.53, Wbcc=8406.0), which may mildly inflate test separation."
    )


# ==============================================================================
# TASK G: NHANES 2013-2014 CARDIOMETABOLIC / DIABETES SCREENING (NO MED LEAKAGE)
# ==============================================================================
def run_nhanes_cardiometabolic():
    demo = pd.read_csv(os.path.join(RAW_DIR, "demographic.csv"),
                       usecols=["SEQN", "SDDSRVYR", "RIAGENDR", "RIDAGEYR", "WTMEC2YR", "SDMVSTRA", "SDMVPSU"])
    exam = pd.read_csv(os.path.join(RAW_DIR, "examination.csv"),
                       usecols=["SEQN", "BMXBMI", "BMXWAIST", "BPXSY1", "BPXDI1"])
    labs = pd.read_csv(os.path.join(RAW_DIR, "labs.csv"),
                       usecols=["SEQN", "LBXGH", "LBXTC", "LBDHDD"])
    quest = pd.read_csv(os.path.join(RAW_DIR, "questionnaire.csv"),
                        usecols=["SEQN", "DIQ010", "BPQ020"])

    # Join compatible Cycle 8 components on SEQN (excluding medications.csv to prevent leakage)
    df = demo.merge(exam, on="SEQN", how="inner").merge(labs, on="SEQN", how="inner").merge(quest, on="SEQN", how="inner")
    # Filter to adults >= 20 years (where HbA1c & BPQ020 are consistently collected)
    df = df[df["RIDAGEYR"] >= 20].copy()

    # Recode NHANES special missing codes (7, 9) in DIQ010 & BPQ020
    for col in ["DIQ010", "BPQ020"]:
        df[col] = df[col].replace({7: np.nan, 9: np.nan, 77: np.nan, 99: np.nan})

    # Defensible Target: Clinical Diabetes / Hyperglycemia (LBXGH >= 6.5% OR DIQ010 == 1)
    # Only keep rows where target can be defined cleanly (LBXGH non-null or DIQ010 in {1, 2})
    valid_target = df["LBXGH"].notna() | df["DIQ010"].isin([1.0, 2.0])
    df = df[valid_target].copy()
    df["diabetes_risk_target"] = np.where((df["LBXGH"] >= 6.5) | (df["DIQ010"] == 1.0), 1, 0)

    # Non-leaking predictors: Age, Gender (1=M, 2=F -> 1/0), BMI, Waist, Systolic BP, Diastolic BP, Total Chol, HDL Chol
    # Note: LBXGH and DIQ010 and medications are strictly EXCLUDED from X!
    df["gender"] = df["RIAGENDR"].apply(lambda x: 1 if x == 1 else 0)
    feature_cols = ["RIDAGEYR", "gender", "BMXBMI", "BMXWAIST", "BPXSY1", "BPXDI1", "LBXTC", "LBDHDD"]

    # Save engineered NHANES dataset
    keep_cols = ["SEQN", "WTMEC2YR", "SDMVSTRA", "SDMVPSU"] + feature_cols + ["diabetes_risk_target"]
    df[keep_cols].to_csv(os.path.join(FEAT_DIR, "nhanes_2013_2014_adults.csv"), index=False)

    prep = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), feature_cols)
    ])
    candidates = {
        "Baseline (Dummy)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression (Balanced)": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE),
        "Decision Tree (Balanced)": DecisionTreeClassifier(max_depth=5, class_weight="balanced", random_state=RANDOM_STATE),
        "Random Forest (Balanced)": RandomForestClassifier(n_estimators=150, max_depth=8, class_weight="balanced", random_state=RANDOM_STATE),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, max_depth=3, random_state=RANDOM_STATE),
    }
    return evaluate_candidates(
        df[feature_cols], df["diabetes_risk_target"], prep, candidates,
        os.path.join(MODELS_DIR, "nhanes_cardiometabolic"), "nhanes_cardiometabolic",
        "NHANES 2013–2014 Adult Diabetes Risk", "NHANES Cycle 8 (demographic+examination+labs+questionnaire)",
        feature_cols, {"0": "Low Cardiometabolic Diabetes Risk", "1": "Elevated Diabetes Risk"},
        "Joined Cycle 8 adults >=20 on SEQN. Target = (LBXGH >= 6.5% OR DIQ010 == 1). Medications, LBXGH, and DIQ010 strictly excluded from features to prevent leakage."
    )


def main():
    print("=" * 70)
    print("STARTING PHASE 4-8 ML LIFECYCLE PIPELINE")
    print("=" * 70)

    meta_heart_comb, meta_heart_clev = run_heart_disease()
    meta_pima = run_pima_diabetes()
    meta_liver = run_ilpd_liver()
    meta_kidney = run_kidney_ckd()
    meta_nhanes = run_nhanes_cardiometabolic()

    registry = {
        "registry_version": "2.0.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "models": {
            "heart_disease": meta_heart_comb,
            "heart_disease_cleveland": meta_heart_clev,
            "diabetes_pima": meta_pima,
            "liver_disease": meta_liver,
            "kidney_disease": meta_kidney,
            "nhanes_cardiometabolic": meta_nhanes,
            "obesity_classification": {
                "task_key": "obesity_classification",
                "title": "Obesity Level Classification",
                "status": "pending",
                "reason": "Missing ObesityDataSet_raw_and_data_sinthetic.csv (only notebook present in archive).",
            },
            "blood_cell_cancer": {
                "task_key": "blood_cell_cancer",
                "title": "Blood Cell Cancer Image Classification",
                "status": "pending",
                "reason": "Missing bloodcells_dataset/ image directory (only notebook present in archive).",
            },
        },
    }
    reg_path = os.path.join(MODELS_DIR, "model_registry.json")
    with open(reg_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2)

    print("\nModel registry saved to:", reg_path)
    print("All valid ML pipelines completed successfully!")


if __name__ == "__main__":
    main()
