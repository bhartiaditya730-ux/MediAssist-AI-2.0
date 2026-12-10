"""
Master Training and Comparative Evaluation Runner
Executes all 4 experiments and generates comparison plots.
"""

import os
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

import ml_models.train_pima as pima
import ml_models.train_diabetes_large as diab_large
import ml_models.train_lung_cancer as lung
import ml_models.train_insurance as insurance

COMPARISON_DIR = r"D:\python_ml_project\ml_models\comparison"
os.makedirs(COMPARISON_DIR, exist_ok=True)


def plot_classification_comparison(results_dict, dataset_name, filename):
    data = []
    for model_name, metrics in results_dict.items():
        data.append({
            'Model': model_name,
            'Accuracy': metrics['accuracy'],
            'Precision': metrics['precision'],
            'Recall': metrics['recall'],
            'F1-Score': metrics['f1_score'],
            'ROC-AUC': metrics['roc_auc']
        })
    df = pd.DataFrame(data)
    
    # Melt for grouped barplot
    df_melt = pd.melt(df, id_vars=['Model'], var_name='Metric', value_name='Score')
    
    plt.figure(figsize=(10, 5))
    sns.barplot(data=df_melt, x='Metric', y='Score', hue='Model', palette='Set2')
    plt.title(f"Model Performance Comparison: {dataset_name}")
    plt.ylim(0, 1.05)
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, filename), dpi=200)
    plt.close()


def main():
    print("=================================================================")
    print("STARTING FULL ML EXPERIMENTATION PIPELINE (PHASE 4 STAGE 2)")
    print("=================================================================\n")
    
    # 1. Experiment A
    res_pima = pima.train_and_evaluate()
    plot_classification_comparison(
        res_pima['test_evaluation'], "PIMA Diabetes", "pima_comparison.png"
    )
    
    # 2. Experiment B
    res_diab_large = diab_large.train_and_evaluate()
    plot_classification_comparison(
        res_diab_large['test_evaluation'], "Large Diabetes (N=100k)", "large_diabetes_comparison.png"
    )
    
    # 3. Experiment C
    res_lung = lung.train_and_evaluate()
    plot_classification_comparison(
        res_lung['test_evaluation'], "Lung Cancer Symptoms", "lung_cancer_comparison.png"
    )
    
    # 4. Experiment D
    res_ins = insurance.train_and_evaluate()
    
    print("\n=================================================================")
    print("ALL 4 EXPERIMENTS COMPLETED AND COMPARISON CHARTS GENERATED")
    print("=================================================================")


if __name__ == "__main__":
    main()
