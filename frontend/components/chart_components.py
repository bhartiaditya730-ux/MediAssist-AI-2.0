"""
Interactive Plotly Chart Components for Healthcare SaaS Analytics.
All charts consume actual backend / model registry data.
"""

from typing import Any, Dict, List
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from frontend.components.style import COLORS


def plot_model_metrics_chart(models_data: Dict[str, Any]) -> None:
    """Plot verified Test Accuracy, F1-Score, and ROC-AUC across active models."""
    rows = []
    for key, meta in models_data.items():
        if not meta.get("loaded"):
            continue
        tm = meta.get("best_test_metrics", {})
        if not tm:
            continue
        rows.append(
            {
                "Model": meta.get("title", key),
                "Accuracy (%)": round(float(tm.get("accuracy", 0.0)) * 100, 2),
                "F1-Score (%)": round(float(tm.get("f1_score", 0.0)) * 100, 2),
                "ROC-AUC (%)": round(float(tm.get("roc_auc", 0.0)) * 100, 2),
            }
        )

    if not rows:
        st.info("No active model evaluation metrics available.")
        return

    df = pd.DataFrame(rows)
    df_melted = df.melt(id_vars="Model", var_name="Metric", value_name="Score (%)")

    fig = px.bar(
        df_melted,
        x="Model",
        y="Score (%)",
        color="Metric",
        barmode="group",
        color_discrete_sequence=[COLORS["primary"], COLORS["dark_blue"], "#38BDF8"],
        text_auto=".1f",
    )
    fig.update_layout(
        margin=dict(l=16, r=16, t=24, b=16),
        height=350,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis=dict(range=[0, 108], gridcolor="#E5E7EB"),
        xaxis=dict(title=""),
        font=dict(family="Inter, sans-serif", color=COLORS["text_primary"]),
    )
    st.plotly_chart(fig, width="stretch")


def plot_prediction_distribution_chart(predictions: List[Dict[str, Any]]) -> None:
    """Plot distribution of predicted conditions from actual MySQL prediction history."""
    if not predictions:
        st.info("No prediction records available to chart.")
        return

    df = pd.DataFrame(predictions)
    counts = df["predicted_disease"].value_counts().reset_index()
    counts.columns = ["Condition", "Count"]

    fig = px.pie(
        counts,
        names="Condition",
        values="Count",
        hole=0.52,
        color_discrete_sequence=[
            COLORS["primary"],
            COLORS["dark_blue"],
            "#38BDF8",
            "#10B981",
            "#F59E0B",
            "#6366F1",
        ],
    )
    fig.update_layout(
        margin=dict(l=12, r=12, t=20, b=12),
        height=300,
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="top", y=-0.05),
        font=dict(family="Inter, sans-serif", color=COLORS["text_primary"]),
    )
    st.plotly_chart(fig, width="stretch")


def plot_prediction_timeline_chart(predictions: List[Dict[str, Any]]) -> None:
    """Plot prediction confidence/probability over time from actual MySQL prediction history."""
    if not predictions:
        st.info("No prediction timeline data available.")
        return

    df = pd.DataFrame(predictions).copy()
    if "created_at" not in df.columns or "confidence" not in df.columns:
        st.info("Prediction timestamp or probability fields unavailable.")
        return

    df["created_at_dt"] = pd.to_datetime(df["created_at"], errors="coerce")
    df = df.dropna(subset=["created_at_dt"]).sort_values("created_at_dt")
    if df.empty:
        st.info("No valid timestamps found for timeline chart.")
        return

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["created_at_dt"],
            y=df["confidence"].astype(float),
            mode="lines+markers",
            text=df["predicted_disease"],
            hovertemplate="<b>%{text}</b><br>Date: %{x}<br>Probability: %{y:.1f}%<extra></extra>",
            line=dict(color=COLORS["primary"], width=2.5),
            marker=dict(size=8, color=COLORS["dark_blue"]),
        )
    )
    fig.update_layout(
        margin=dict(l=16, r=16, t=20, b=16),
        height=300,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(title="Model Probability (%)", range=[0, 105], gridcolor="#E5E7EB"),
        xaxis=dict(title="", gridcolor="#F3F4F6"),
        font=dict(family="Inter, sans-serif", color=COLORS["text_primary"]),
    )
    st.plotly_chart(fig, width="stretch")


def plot_health_records_trend_chart(health_records: List[Dict[str, Any]]) -> None:
    """Plot symptom count and severity trend over time from actual MySQL health records."""
    if not health_records or len(health_records) < 2:
        st.info("Add at least two health intake records to view your health-record trend chart.")
        return

    df = pd.DataFrame(health_records).copy()
    if "created_at" not in df.columns:
        st.info("Health record timestamps are unavailable.")
        return

    df["created_at_dt"] = pd.to_datetime(df["created_at"], errors="coerce")
    df = df.dropna(subset=["created_at_dt"]).sort_values("created_at_dt")
    if len(df) < 2:
        st.info("At least two timestamped health records are required for a trend chart.")
        return

    df["symptom_count"] = df["symptoms"].apply(lambda x: len(x) if isinstance(x, list) else 0)
    sev_label = df["severity"].fillna("Unknown") if "severity" in df.columns else "Unknown"

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["created_at_dt"],
            y=df["symptom_count"],
            mode="lines+markers",
            text=sev_label,
            hovertemplate="<b>Date:</b> %{x}<br><b>Symptoms Logged:</b> %{y}<br><b>Severity:</b> %{text}<extra></extra>",
            line=dict(color=COLORS["success"], width=2.5),
            marker=dict(size=8, color=COLORS["dark_blue"]),
        )
    )
    fig.update_layout(
        margin=dict(l=16, r=16, t=20, b=16),
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(title="Logged Symptoms", rangemode="tozero", gridcolor="#E5E7EB"),
        xaxis=dict(title="", gridcolor="#F3F4F6"),
        font=dict(family="Inter, sans-serif", color=COLORS["text_primary"]),
    )
    st.plotly_chart(fig, width="stretch")
