"""
Reusable KPI Metric Card & Empty State Components (Light/Dark Theme Aware).
"""

from typing import Optional
import streamlit as st
from frontend.components.style import get_theme_colors


def render_metric_card(
    label: str,
    value: str,
    subtitle: str = "",
    icon: str = "📊",
    accent_bg: Optional[str] = None,
    accent_fg: Optional[str] = None,
) -> None:
    """Render a clean KPI card with icon, metric value, and subtitle."""
    colors = get_theme_colors()
    bg = accent_bg or colors["light_blue"]
    fg = accent_fg or colors["dark_blue"]
    st.markdown(
        f"""
        <div class="hc-kpi">
            <div class="hc-kpi-top">
                <span class="hc-kpi-label">{label}</span>
                <span class="hc-kpi-icon" style="background-color:{bg}; color:{fg};">{icon}</span>
            </div>
            <div class="hc-kpi-value">{value}</div>
            <div class="hc-kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(title: str, message: str, icon: str = "ℹ️") -> None:
    """Render a consistent, clean empty-state card when no data is available."""
    st.markdown(
        f"""
        <div class="hc-empty-state">
            <div style="font-size:1.5rem; margin-bottom:0.35rem;">{icon}</div>
            <div class="hc-empty-title">{title}</div>
            <div style="font-size:0.88rem;">{message}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
