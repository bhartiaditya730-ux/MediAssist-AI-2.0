"""
Interactive Plotly Visualizations for Explainable AI (SHAP & LIME).
Follows the MediAssist AI medical theme.
"""

from typing import Any, Dict
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def plot_shap_local_waterfall(shap_res: Dict[str, Any]) -> None:
    """Render local SHAP feature contributions (positive vs negative) for a single prediction."""
    contribs = shap_res.get("contributions", [])
    if not contribs:
        st.info("No SHAP feature contributions available.")
        return
    df = pd.DataFrame(contribs).iloc[::-1]  # largest magnitude at top
    colors = ["#DC2626" if v >= 0 else "#2563EB" for v in df["shap_value"]]
    labels = [f"{r['feature']} ({r['feature_value']})" for _, r in df.iterrows()]

    fig = go.Figure(
        go.Bar(
            x=df["shap_value"],
            y=labels,
            orientation="h",
            marker_color=colors,
            text=[f"{v:+.4f}" for v in df["shap_value"]],
            textposition="outside",
        )
    )
    fig.update_layout(
        title=(
            f"Local SHAP Contributions ({shap_res.get('explainer_name')}) — "
            f"{shap_res.get('model_id')} | Class: {shap_res.get('explained_class_label')}"
        ),
        xaxis_title=f"SHAP Contribution ({shap_res.get('output_space', 'model_output')})",
        yaxis_title="Input Feature (Observed Value)",
        template="plotly_white",
        height=max(320, 32 * len(df) + 90),
        margin=dict(l=30, r=40, t=50, b=40),
    )
    fig.add_vline(x=0, line_width=1.5, line_color="#6B7280")
    st.plotly_chart(fig, width="stretch")


def plot_lime_local_chart(lime_res: Dict[str, Any]) -> None:
    """Render local LIME surrogate feature weights for a single prediction."""
    contribs = lime_res.get("contributions", [])
    if not contribs:
        st.info("No LIME feature contributions available.")
        return
    df = pd.DataFrame(contribs).iloc[::-1]
    colors = ["#DC2626" if v >= 0 else "#059669" for v in df["lime_weight"]]

    fig = go.Figure(
        go.Bar(
            x=df["lime_weight"],
            y=df["condition"],
            orientation="h",
            marker_color=colors,
            text=[f"{v:+.4f}" for v in df["lime_weight"]],
            textposition="outside",
        )
    )
    fig.update_layout(
        title=(
            f"Local LIME Explanation (num_samples={lime_res.get('num_samples')}) — "
            f"{lime_res.get('model_id')} | Class: {lime_res.get('explained_class_label')}"
        ),
        xaxis_title="LIME Local Surrogate Weight",
        yaxis_title="Feature Condition",
        template="plotly_white",
        height=max(320, 32 * len(df) + 90),
        margin=dict(l=30, r=40, t=50, b=40),
    )
    fig.add_vline(x=0, line_width=1.5, line_color="#6B7280")
    st.plotly_chart(fig, width="stretch")


def plot_global_shap_importance(global_res: Dict[str, Any]) -> None:
    """Render global mean(|SHAP|) feature importance across a reference sample."""
    ranked = global_res.get("global_importance", [])
    if not ranked:
        st.info("No global feature importance data available.")
        return
    df = pd.DataFrame(ranked).iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=df["mean_abs_shap"],
            y=df["feature"],
            orientation="h",
            marker_color="#1976D2",
            text=[f"{v:.4f}" for v in df["mean_abs_shap"]],
            textposition="outside",
        )
    )
    fig.update_layout(
        title=(
            f"Global Feature Importance (Mean |SHAP|, n={global_res.get('sample_count')}) — "
            f"{global_res.get('model_id')} ({global_res.get('explainer_name')})"
        ),
        xaxis_title="Mean |SHAP Value| (Dataset-Level Importance, Not Causation)",
        yaxis_title="Feature",
        template="plotly_white",
        height=max(320, 32 * len(df) + 90),
        margin=dict(l=30, r=40, t=50, b=40),
    )
    st.plotly_chart(fig, width="stretch")
