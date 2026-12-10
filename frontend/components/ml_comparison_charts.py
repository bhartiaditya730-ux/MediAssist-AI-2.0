"""
Interactive Plotly Charts for Advanced ML Model Comparison & Analytics.
"""

from typing import Any, Dict, List
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from frontend.components.style import COLORS


def render_comparison_table(results: List[Dict[str, Any]]) -> None:
    rows = []
    for r in results:
        m = r["metrics"]
        rc = m.get("repeated_cv", {})
        rc_str = f"{rc['mean']:.4f} ± {rc['std']:.4f} (CI95 ±{rc['ci95']:.4f})" if rc else "N/A"
        rows.append(
            {
                "Algorithm": r["algorithm_name"],
                "Accuracy": m["accuracy"],
                "Precision": m["precision"],
                "Recall": m["recall"],
                "F1-Score": m["f1_score"],
                "Specificity": m["specificity"],
                "ROC-AUC": m["roc_auc"],
                "PR-AUC": m["pr_auc"],
                "Brier": m.get("brier_score"),
                "CV Mean (F1)": m["cv_mean"],
                "CV Std": m["cv_std"],
                "Repeated CV (3x)": rc_str,
                "Gen. Gap (F1)": m["generalization_gap_f1"],
                "Duration (s)": m["training_duration_sec"],
            }
        )
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def plot_performance_bar(results: List[Dict[str, Any]]) -> None:
    rows = []
    for r in results:
        m = r["metrics"]
        for metric_label, key in [
            ("Accuracy", "accuracy"),
            ("Precision", "precision"),
            ("Recall", "recall"),
            ("F1-Score", "f1_score"),
            ("ROC-AUC", "roc_auc"),
        ]:
            rows.append({"Algorithm": r["algorithm_name"], "Metric": metric_label, "Score": m[key]})

    fig = px.bar(
        pd.DataFrame(rows),
        x="Algorithm",
        y="Score",
        color="Metric",
        barmode="group",
        text_auto=".3f",
        color_discrete_sequence=[COLORS["primary"], COLORS["dark_blue"], "#38BDF8", "#10B981", "#6366F1"],
    )
    fig.update_layout(
        height=370,
        yaxis=dict(range=[0, 1.08], gridcolor="#E5E7EB"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=16, r=16, t=24, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_roc_comparison(results: List[Dict[str, Any]]) -> None:
    fig = go.Figure()
    for r in results:
        rc = r["metrics"].get("roc_curve", {})
        auc_v = r["metrics"].get("roc_auc", 0.0)
        fig.add_trace(
            go.Scatter(
                x=rc.get("fpr", []),
                y=rc.get("tpr", []),
                mode="lines",
                name=f"{r['algorithm_name']} (AUC={auc_v:.3f})",
                line=dict(width=2.3),
            )
        )
    fig.add_trace(
        go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Random Baseline", line=dict(dash="dash", color="#9CA3AF"))
    )
    fig.update_layout(
        title="Test-Set ROC Curves",
        xaxis_title="False Positive Rate",
        yaxis_title="True Positive Rate",
        height=350,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_pr_comparison(results: List[Dict[str, Any]]) -> None:
    fig = go.Figure()
    prevalence = results[0]["metrics"].get("baseline_prevalence", 0.5) if results else 0.5
    for r in results:
        pc = r["metrics"].get("pr_curve", {})
        pr_auc = r["metrics"].get("pr_auc", 0.0)
        fig.add_trace(
            go.Scatter(
                x=pc.get("recall", []),
                y=pc.get("precision", []),
                mode="lines",
                name=f"{r['algorithm_name']} (PR-AUC={pr_auc:.3f})",
                line=dict(width=2.3),
            )
        )
    fig.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[prevalence, prevalence],
            mode="lines",
            name=f"Baseline Prevalence ({prevalence:.2f})",
            line=dict(dash="dash", color="#9CA3AF"),
        )
    )
    fig.update_layout(
        title="Test-Set Precision-Recall Curves",
        xaxis_title="Recall",
        yaxis_title="Precision",
        height=350,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_cv_variability(results: List[Dict[str, Any]]) -> None:
    fig = go.Figure()
    algos = [r["algorithm_name"] for r in results]
    means = [r["metrics"]["cv_mean"] for r in results]
    stds = [r["metrics"]["cv_std"] for r in results]
    fig.add_trace(
        go.Bar(
            x=algos,
            y=means,
            error_y=dict(type="data", array=stds, visible=True),
            marker_color=COLORS["primary"],
            name="CV F1 Mean ± Std",
        )
    )
    fig.update_layout(
        title="Stratified K-Fold CV Mean ± Std (Training Split)",
        yaxis=dict(range=[0, 1.08], gridcolor="#E5E7EB"),
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_cv_folds_line(results: List[Dict[str, Any]]) -> None:
    fig = go.Figure()
    for r in results:
        folds = r["metrics"].get("cv_fold_scores", [])
        fig.add_trace(
            go.Scatter(
                x=[f"Fold {i+1}" for i in range(len(folds))],
                y=folds,
                mode="lines+markers",
                name=r["algorithm_name"],
            )
        )
    fig.update_layout(
        title="Fold-by-Fold Cross-Validation F1 Scores",
        yaxis=dict(range=[0, 1.05], gridcolor="#E5E7EB"),
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_train_vs_test_gap(results: List[Dict[str, Any]]) -> None:
    rows = []
    for r in results:
        m = r["metrics"]
        rows.append({"Algorithm": r["algorithm_name"], "Split": "Train F1", "Score": m["train_f1"]})
        rows.append({"Algorithm": r["algorithm_name"], "Split": "Test F1", "Score": m["f1_score"]})

    fig = px.bar(
        pd.DataFrame(rows),
        x="Algorithm",
        y="Score",
        color="Split",
        barmode="group",
        text_auto=".3f",
        color_discrete_sequence=[COLORS["dark_blue"], "#10B981"],
    )
    fig.update_layout(
        title="Training vs. Held-Out Test F1 (Generalization Gap)",
        yaxis=dict(range=[0, 1.08], gridcolor="#E5E7EB"),
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_confusion_matrices(results: List[Dict[str, Any]]) -> None:
    cols = st.columns(min(3, len(results)))
    for idx, r in enumerate(results):
        m = r["metrics"]
        cm = m["confusion_matrix"]
        with cols[idx % len(cols)]:
            fig = px.imshow(
                cm,
                text_auto=True,
                x=["Pred 0", "Pred 1"],
                y=["True 0", "True 1"],
                color_continuous_scale="Blues",
                aspect="equal",
            )
            fig.update_layout(
                title=f"{r['algorithm_name']}<br><sup>TN={m['tn']} FP={m['fp']} FN={m['fn']} TP={m['tp']}</sup>",
                height=280,
                coloraxis_showscale=False,
                margin=dict(l=10, r=10, t=48, b=10),
            )
            st.plotly_chart(fig, width="stretch")


def plot_permutation_importance(result: Dict[str, Any]) -> None:
    imp = result["metrics"].get("permutation_importance", [])
    if not imp:
        st.info("Feature importance unavailable for this model.")
        return
    df = pd.DataFrame(imp).sort_values("importance", ascending=True)
    fig = px.bar(
        df,
        x="importance",
        y="feature",
        orientation="h",
        title=f"Held-Out Permutation Importance — {result['algorithm_name']}",
        color_discrete_sequence=[COLORS["primary"]],
    )
    fig.update_layout(
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_learning_curve(result: Dict[str, Any]) -> None:
    lc = result["metrics"].get("learning_curve", {})
    if not lc or not lc.get("train_sizes"):
        st.info("Learning curve data unavailable.")
        return
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=lc["train_sizes"],
            y=lc["train_mean"],
            error_y=dict(type="data", array=lc["train_std"], visible=True),
            mode="lines+markers",
            name="Training F1",
            line=dict(color=COLORS["dark_blue"]),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=lc["train_sizes"],
            y=lc["val_mean"],
            error_y=dict(type="data", array=lc["val_std"], visible=True),
            mode="lines+markers",
            name="CV Validation F1",
            line=dict(color="#10B981"),
        )
    )
    fig.update_layout(
        title=f"Learning Curve — {result['algorithm_name']}",
        xaxis_title="Training Samples",
        yaxis_title="F1-Score",
        yaxis=dict(range=[0, 1.08], gridcolor="#E5E7EB"),
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_calibration_curves(results: List[Dict[str, Any]]) -> None:
    fig = go.Figure()
    any_curve = False
    for r in results:
        cc = r["metrics"].get("calibration_curve", {})
        brier = r["metrics"].get("brier_score")
        if cc and cc.get("prob_pred"):
            any_curve = True
            b_txt = f" (Brier={brier:.3f})" if brier is not None else ""
            fig.add_trace(
                go.Scatter(
                    x=cc["prob_pred"],
                    y=cc["prob_true"],
                    mode="lines+markers",
                    name=f"{r['algorithm_name']}{b_txt}",
                )
            )
    if not any_curve:
        st.info("Calibration curve unavailable for selected models.")
        return
    fig.add_trace(
        go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Perfect Calibration", line=dict(dash="dash", color="#9CA3AF"))
    )
    fig.update_layout(
        title="Calibration Curves & Brier Scores (Test Set)",
        xaxis_title="Mean Predicted Probability",
        yaxis_title="Fraction of Positives",
        height=350,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")


def plot_threshold_analysis(result: Dict[str, Any]) -> None:
    rows = result["metrics"].get("threshold_analysis", [])
    if not rows:
        st.info("Threshold analysis unavailable for this model.")
        return
    df = pd.DataFrame(rows)
    fig = go.Figure()
    for col, label in [
        ("sensitivity", "Sensitivity (Recall)"),
        ("specificity", "Specificity"),
        ("precision", "Precision"),
        ("f1_score", "F1-Score"),
    ]:
        fig.add_trace(go.Scatter(x=df["threshold"], y=df[col], mode="lines+markers", name=label))
    fig.update_layout(
        title=f"Threshold Trade-off Analysis — {result['algorithm_name']} (Exploratory Only)",
        xaxis_title="Probability Threshold",
        yaxis_title="Score",
        yaxis=dict(range=[0, 1.05], gridcolor="#E5E7EB"),
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=40, b=16),
    )
    st.plotly_chart(fig, width="stretch")
