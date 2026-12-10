"""
Interactive Plotly Visualizations for PyTorch Deep Neural Network Experiments.
Follows the MediAssist AI medical theme.
"""

from typing import Any, Dict, List
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def plot_dnn_loss_curves(history: List[Dict[str, Any]]) -> None:
    """Plot Training Loss vs Validation Loss over epochs."""
    if not history:
        st.info("No training loss history available.")
        return
    df = pd.DataFrame(history)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["epoch"],
            y=df["train_loss"],
            mode="lines+markers",
            name="Training Loss",
            line=dict(color="#1D4ED8", width=2.5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["epoch"],
            y=df["val_loss"],
            mode="lines+markers",
            name="Validation Loss",
            line=dict(color="#DC2626", width=2.5, dash="dash"),
        )
    )
    fig.update_layout(
        title="Training vs Validation Loss",
        xaxis_title="Epoch",
        yaxis_title="Loss",
        template="plotly_white",
        height=340,
        margin=dict(l=30, r=20, t=45, b=35),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig, width="stretch")


def plot_dnn_accuracy_curves(history: List[Dict[str, Any]]) -> None:
    """Plot Training Accuracy vs Validation Accuracy over epochs."""
    if not history:
        st.info("No training accuracy history available.")
        return
    df = pd.DataFrame(history)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["epoch"],
            y=df["train_acc"],
            mode="lines+markers",
            name="Training Accuracy",
            line=dict(color="#059669", width=2.5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["epoch"],
            y=df["val_acc"],
            mode="lines+markers",
            name="Validation Accuracy",
            line=dict(color="#D97706", width=2.5, dash="dash"),
        )
    )
    fig.update_layout(
        title="Training vs Validation Accuracy",
        xaxis_title="Epoch",
        yaxis_title="Accuracy",
        yaxis=dict(range=[0, 1.05]),
        template="plotly_white",
        height=340,
        margin=dict(l=30, r=20, t=45, b=35),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig, width="stretch")


def plot_dnn_baseline_comparison(comparison_rows: List[Dict[str, Any]]) -> None:
    """Compare PyTorch ANN against traditional ML baselines on Accuracy, F1, and ROC-AUC."""
    if not comparison_rows:
        st.info("No baseline comparison metrics available.")
        return
    df = pd.DataFrame(comparison_rows)
    fig = go.Figure()
    for metric_col, label, color in [
        ("accuracy", "Test Accuracy", "#2563EB"),
        ("f1_score", "Test F1-Score", "#059669"),
        ("roc_auc", "Test ROC-AUC", "#7C3AED"),
    ]:
        if metric_col in df.columns:
            fig.add_trace(
                go.Bar(
                    name=label,
                    x=df["model_name"],
                    y=df[metric_col].fillna(0),
                    marker_color=color,
                    text=[f"{v:.3f}" if pd.notna(v) else "N/A" for v in df[metric_col]],
                    textposition="outside",
                )
            )
    fig.update_layout(
        title="Untouched Test-Set Comparison: PyTorch ANN vs Baselines",
        barmode="group",
        yaxis=dict(range=[0, 1.15]),
        template="plotly_white",
        height=370,
        margin=dict(l=30, r=20, t=45, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig, width="stretch")


def plot_dnn_confusion_matrix(cm: List[List[int]], class_names: List[str]) -> None:
    """Render an annotated confusion matrix heatmap for the PyTorch ANN."""
    if not cm:
        st.info("No confusion matrix available.")
        return
    labels = class_names if len(class_names) == len(cm) else [f"Class {i}" for i in range(len(cm))]
    fig = go.Figure(
        data=go.Heatmap(
            z=cm,
            x=[f"Pred: {l}" for l in labels],
            y=[f"True: {l}" for l in labels],
            colorscale="Blues",
            text=cm,
            texttemplate="%{text}",
            showscale=True,
        )
    )
    fig.update_layout(
        title="PyTorch ANN Confusion Matrix (Untouched Test Set)",
        template="plotly_white",
        height=340,
        margin=dict(l=40, r=20, t=45, b=40),
    )
    st.plotly_chart(fig, width="stretch")
