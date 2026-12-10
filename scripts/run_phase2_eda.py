"""
Phase 2: Comprehensive Exploratory Data Analysis (EDA) Script
Generates statistical profiles, quality checks, and visualizations in reports/figures/
for all approved datasets in data/raw/. Does NOT train any ML models.
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="Set2")

RAW_DIR = r"D:\python_ml_project\data\raw"
FIG_DIR = r"D:\python_ml_project\reports\figures"
os.makedirs(FIG_DIR, exist_ok=True)


def iqr_outlier_counts(df: pd.DataFrame, numeric_cols: list) -> dict:
    outliers = {}
    for col in numeric_cols:
        s = df[col].dropna()
        if len(s) < 4:
            continue
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            outliers[col] = 0
            continue
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers[col] = int(((s < low) | (s > high)).sum())
    return outliers


def basic_profile(df: pd.DataFrame, name: str, target_col: str = None) -> dict:
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = [c for c in df.columns if c not in num_cols]
    missing_counts = df.isna().sum()
    missing_pct = (missing_counts / len(df) * 100).round(2)
    info = {
        "name": name,
        "rows": int(df.shape[0]),
        "cols": int(df.shape[1]),
        "columns": list(df.columns),
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
        "numeric_cols": num_cols,
        "categorical_cols": cat_cols,
        "missing_total": int(missing_counts.sum()),
        "missing_by_col": {c: {"count": int(missing_counts[c]), "pct": float(missing_pct[c])}
                           for c in df.columns if missing_counts[c] > 0},
        "duplicates": int(df.duplicated().sum()),
        "unique_counts": {c: int(df[c].nunique(dropna=True)) for c in df.columns},
        "iqr_outliers": iqr_outlier_counts(df, [c for c in num_cols if c != target_col]),
    }
    if target_col and target_col in df.columns:
        vc = df[target_col].value_counts(dropna=False)
        info["target_col"] = target_col
        info["target_dist"] = {str(k): int(v) for k, v in vc.items()}
        info["target_pct"] = {str(k): round(float(v / len(df) * 100), 2) for k, v in vc.items()}
    if num_cols:
        desc = df[num_cols].describe().T[["mean", "std", "min", "50%", "max"]].round(3)
        info["numeric_summary"] = desc.to_dict(orient="index")
    return info


def plot_standard_suite(df: pd.DataFrame, prefix: str, title_prefix: str, target_col: str = None):
    num_cols = [c for c in df.select_dtypes(include=[np.number]).columns if c != target_col]

    # 1. Missing value heatmap (if any missing or small dataset)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.heatmap(df.isna(), cbar=False, yticklabels=False, cmap="viridis", ax=ax)
    ax.set_title(f"{title_prefix} — Missing Value Heatmap")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, f"{prefix}_missing_heatmap.png"), dpi=130)
    plt.close(fig)

    # 2. Correlation heatmap
    corr_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(corr_cols) >= 2:
        fig, ax = plt.subplots(figsize=(10, 8))
        corr = df[corr_cols].corr()
        sns.heatmap(corr, annot=len(corr_cols) <= 15, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
        ax.set_title(f"{title_prefix} — Feature Correlation Heatmap")
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, f"{prefix}_correlation_heatmap.png"), dpi=130)
        plt.close(fig)

    # 3. Target distribution
    if target_col and target_col in df.columns:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.countplot(x=target_col, data=df, ax=ax)
        ax.set_title(f"{title_prefix} — Target Distribution ({target_col})")
        for p in ax.patches:
            ax.annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2., p.get_height()),
                        ha="center", va="bottom", fontsize=9)
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, f"{prefix}_target_dist.png"), dpi=130)
        plt.close(fig)

    # 4. Histograms of numeric features
    if num_cols:
        n = len(num_cols[:16])
        ncols = 4
        nrows = int(np.ceil(n / ncols))
        fig, axes = plt.subplots(nrows, ncols, figsize=(14, 3.2 * nrows))
        axes = np.array(axes).reshape(-1)
        for i, col in enumerate(num_cols[:16]):
            sns.histplot(df[col].dropna(), kde=True, ax=axes[i], bins=20)
            axes[i].set_title(col, fontsize=10)
        for j in range(n, len(axes)):
            axes[j].axis("off")
        fig.suptitle(f"{title_prefix} — Numerical Distributions", y=1.01, fontsize=12)
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, f"{prefix}_histograms.png"), dpi=130)
        plt.close(fig)

        # 5. Boxplots (outlier check)
        fig, axes = plt.subplots(nrows, ncols, figsize=(14, 3.0 * nrows))
        axes = np.array(axes).reshape(-1)
        for i, col in enumerate(num_cols[:16]):
            sns.boxplot(x=df[col].dropna(), ax=axes[i])
            axes[i].set_title(col, fontsize=10)
        for j in range(n, len(axes)):
            axes[j].axis("off")
        fig.suptitle(f"{title_prefix} — Outlier Boxplots", y=1.01, fontsize=12)
        plt.tight_layout()
        plt.savefig(os.path.join(FIG_DIR, f"{prefix}_boxplots.png"), dpi=130)
        plt.close(fig)


def analyze_heart_disease() -> dict:
    df_comb = pd.read_csv(os.path.join(RAW_DIR, "heart_disease_combined.csv"))
    df_clev = pd.read_csv(os.path.join(RAW_DIR, "heart_disease_cleveland.csv"))

    prof_comb = basic_profile(df_comb, "heart_disease_combined.csv", "target")
    prof_clev = basic_profile(df_clev, "heart_disease_cleveland.csv", "target")

    # Overlap check: compare Cleveland subset in combined vs heart_disease_cleveland.csv
    comb_clev_sub = df_comb[df_comb["source"] == "cleveland"].drop(columns=["source"]).reset_index(drop=True)
    exact_match = comb_clev_sub.equals(df_clev.astype(comb_clev_sub.dtypes))
    # Row-level hash match ignoring index
    clev_tuples = set(df_clev.fillna(-999).apply(tuple, axis=1))
    comb_clev_tuples = set(comb_clev_sub.fillna(-999).apply(tuple, axis=1))
    overlap_count = len(clev_tuples.intersection(comb_clev_tuples))

    # Source-wise missingness & zero-cholesterol check
    source_stats = {}
    for src, grp in df_comb.groupby("source"):
        source_stats[src] = {
            "rows": int(len(grp)),
            "target_1_pct": round(float((grp["target"] == 1).mean() * 100), 2),
            "chol_zero_count": int((grp["chol"] == 0).sum()),
            "trestbps_zero_count": int((grp["trestbps"] == 0).sum()),
            "missing_ca": int(grp["ca"].isna().sum()),
            "missing_thal": int(grp["thal"].isna().sum()),
            "missing_slope": int(grp["slope"].isna().sum()),
        }

    plot_standard_suite(df_comb.drop(columns=["source"]), "heart_combined", "Heart Disease (Combined)", "target")
    plot_standard_suite(df_clev, "heart_cleveland", "Heart Disease (Cleveland)", "target")

    # Source comparison plot
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.countplot(x="source", hue="target", data=df_comb, ax=ax)
    ax.set_title("Heart Disease Combined — Target Distribution by Source Cohort")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "heart_source_target_dist.png"), dpi=130)
    plt.close(fig)

    return {
        "combined": prof_comb,
        "cleveland": prof_clev,
        "cleveland_exact_match": exact_match,
        "cleveland_unique_row_overlap": overlap_count,
        "source_breakdown": source_stats,
    }


def analyze_pima() -> dict:
    df = pd.read_csv(os.path.join(RAW_DIR, "diabetes.csv"))
    prof = basic_profile(df, "diabetes.csv", "Outcome")
    zero_invalid_cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    zero_counts = {c: {"count": int((df[c] == 0).sum()), "pct": round(float((df[c] == 0).mean() * 100), 2)}
                   for c in zero_invalid_cols}
    plot_standard_suite(df, "pima_diabetes", "PIMA Diabetes", "Outcome")
    return {"profile": prof, "invalid_zero_counts": zero_counts}


def analyze_ilpd() -> dict:
    df = pd.read_csv(os.path.join(RAW_DIR, "Indian Liver Patient Dataset (ILPD).csv"))
    prof = basic_profile(df, "Indian Liver Patient Dataset (ILPD).csv", "is_patient")
    prof["gender_dist"] = df["gender"].value_counts(dropna=False).to_dict()

    # Column-alignment verification: compare observed medians/ranges against clinical reference ranges
    # Standard UCI ILPD columns: Age, Gender, TB, DB, Alkphos (ALP ~187 U/L), Sgpt (ALT ~35 U/L), Sgot (AST ~42 U/L), TP (~6.5 g/dL), ALB (~3.1 g/dL), A/G Ratio (~0.94)
    col_medians = df.select_dtypes(include=[np.number]).median().round(2).to_dict()
    plot_standard_suite(df, "ilpd_liver", "ILPD Liver Disease", "is_patient")

    fig, ax = plt.subplots(figsize=(6, 4))
    sns.countplot(x="gender", hue="is_patient", data=df, ax=ax)
    ax.set_title("ILPD — Gender vs Liver Patient Status (1=Patient, 2=Non-Patient)")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "ilpd_gender_target.png"), dpi=130)
    plt.close(fig)

    return {"profile": prof, "observed_medians": col_medians}


def analyze_kidney() -> dict:
    df = pd.read_csv(os.path.join(RAW_DIR, "new_model.csv"))
    prof = basic_profile(df, "new_model.csv", "Class")
    # Check repeated imputed-like mode values in continuous columns
    top_freq = {}
    for c in df.columns:
        if c != "Class":
            vc = df[c].value_counts().head(2)
            top_freq[c] = [{"value": float(k), "count": int(v)} for k, v in vc.items()]
    plot_standard_suite(df, "kidney_ckd", "Chronic Kidney Disease (new_model.csv)", "Class")
    return {"profile": prof, "top_repeated_values": top_freq}


def analyze_nhanes() -> dict:
    files = {
        "demographic": "demographic.csv",
        "examination": "examination.csv",
        "labs": "labs.csv",
        "diet": "diet.csv",
        "questionnaire": "questionnaire.csv",
        "medications": "medications.csv",
    }
    summaries = {}
    seqn_sets = {}
    for key, fname in files.items():
        p = os.path.join(RAW_DIR, fname)
        enc = "latin1" if key == "medications" else "utf-8"
        df = pd.read_csv(p, low_memory=False, encoding=enc)
        seqns = df["SEQN"].dropna().astype(int)
        seqn_sets[key] = set(seqns.unique())
        summaries[key] = {
            "rows": int(df.shape[0]),
            "cols": int(df.shape[1]),
            "unique_seqn": int(seqns.nunique()),
            "duplicate_seqn_rows": int(df["SEQN"].duplicated().sum()),
            "missing_cells_pct": round(float(df.isna().sum().sum() / (df.shape[0] * df.shape[1]) * 100), 2),
        }
        if key == "demographic" and "SDDSRVYR" in df.columns:
            summaries[key]["survey_cycles"] = df["SDDSRVYR"].value_counts(dropna=False).to_dict()
        if key == "labs":
            # Check candidate clinical biomarkers (e.g. LBXGH HbA1c, LBXGLU Fasting Glucose)
            for marker in ["LBXGH", "LBXGLU", "LBXTC", "LBDHDD", "LBXSCR"]:
                if marker in df.columns:
                    summaries[key][f"{marker}_non_null"] = int(df[marker].notna().sum())
        if key == "examination":
            for marker in ["BMXBMI", "BPXSY1", "BPXDI1"]:
                if marker in df.columns:
                    summaries[key][f"{marker}_non_null"] = int(df[marker].notna().sum())
        if key == "questionnaire":
            for marker in ["DIQ010", "BPQ020", "MCQ160B", "MCQ160F"]:
                if marker in df.columns:
                    summaries[key][f"{marker}_dist"] = {str(k): int(v) for k, v in df[marker].value_counts(dropna=False).items()}

    # Overlap across all components
    common_all_6 = set.intersection(*seqn_sets.values())
    common_core_5 = set.intersection(seqn_sets["demographic"], seqn_sets["examination"],
                                     seqn_sets["labs"], seqn_sets["diet"], seqn_sets["questionnaire"])

    # Visualize NHANES participant counts & key biomarker distributions
    fig, ax = plt.subplots(figsize=(8, 4))
    names = list(summaries.keys())
    counts = [summaries[k]["unique_seqn"] for k in names]
    sns.barplot(x=names, y=counts, ax=ax)
    ax.set_title("NHANES 2013–2014 (Cycle 8) — Unique SEQN Participants per Component")
    ax.set_ylabel("Unique Participants (SEQN)")
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "nhanes_seqn_counts.png"), dpi=130)
    plt.close(fig)

    # Plot HbA1c & BMI from labs + examination (check actual columns first)
    df_labs_hdr = pd.read_csv(os.path.join(RAW_DIR, "labs.csv"), nrows=0).columns.tolist()
    lab_plot_cols = ["SEQN"] + [c for c in ["LBXGH", "LBXSGL", "LBXTC"] if c in df_labs_hdr]
    df_labs = pd.read_csv(os.path.join(RAW_DIR, "labs.csv"), usecols=lab_plot_cols)
    df_exam = pd.read_csv(os.path.join(RAW_DIR, "examination.csv"), usecols=["SEQN", "BMXBMI", "BPXSY1"])
    df_m = df_labs.merge(df_exam, on="SEQN", how="inner")
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    if "LBXGH" in df_m.columns:
        sns.histplot(df_m["LBXGH"].dropna(), bins=30, kde=True, ax=axes[0])
        axes[0].set_title("NHANES Glycohemoglobin (LBXGH %)")
    elif "LBXSGL" in df_m.columns:
        sns.histplot(df_m["LBXSGL"].dropna(), bins=30, kde=True, ax=axes[0])
        axes[0].set_title("NHANES Serum Glucose (LBXSGL)")
    sns.histplot(df_m["BMXBMI"].dropna(), bins=30, kde=True, ax=axes[1])
    axes[1].set_title("NHANES BMI (BMXBMI)")
    sns.histplot(df_m["BPXSY1"].dropna(), bins=30, kde=True, ax=axes[2])
    axes[2].set_title("NHANES Systolic BP (BPXSY1)")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "nhanes_biomarkers_dist.png"), dpi=130)
    plt.close(fig)

    return {
        "components": summaries,
        "common_seqn_all_6": int(len(common_all_6)),
        "common_seqn_core_5": int(len(common_core_5)),
    }


def main():
    results = {
        "heart_disease": analyze_heart_disease(),
        "pima_diabetes": analyze_pima(),
        "ilpd_liver": analyze_ilpd(),
        "kidney_ckd": analyze_kidney(),
        "nhanes": analyze_nhanes(),
    }
    out_json = r"D:\python_ml_project\reports\phase2_eda_summary.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("Phase 2 EDA completed successfully! Summary saved to:", out_json)
    print("Figures generated:", len(os.listdir(FIG_DIR)))


if __name__ == "__main__":
    main()
