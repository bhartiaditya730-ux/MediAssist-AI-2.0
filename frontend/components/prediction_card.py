"""
Reusable Disease Prediction Module Overview Card.
"""

from typing import Any, Dict
import streamlit as st
from frontend.components.style import COLORS


def render_model_overview_card(
    title: str,
    description: str,
    icon: str,
    model_meta: Dict[str, Any],
    is_pending: bool = False,
) -> None:
    """
    Render a card describing an active or pending ML screening module
    using verified metrics from /api/prediction/models.
    """
    if is_pending:
        badge = "<span class='hc-badge hc-badge-amber'>PENDING DATASET</span>"
        metrics_line = "Companion dataset unavailable — module disabled until verified data is provided."
    elif model_meta and model_meta.get("loaded"):
        m_name = model_meta.get("model_name", "Validated Pipeline")
        m_ver = model_meta.get("version", "")
        tm = model_meta.get("best_test_metrics", {})
        auc = tm.get("roc_auc")
        f1 = tm.get("f1_score")
        acc = tm.get("accuracy")
        parts = []
        if acc is not None:
            parts.append(f"Acc: {acc*100:.1f}%")
        if f1 is not None:
            parts.append(f"F1: {f1*100:.1f}%")
        if auc is not None:
            parts.append(f"ROC-AUC: {auc:.3f}")
        metrics_str = " | ".join(parts) if parts else "Verified pipeline"
        badge = "<span class='hc-badge hc-badge-green'>ACTIVE</span>"
        metrics_line = f"<strong>{m_name}</strong> (v{m_ver}) &bull; {metrics_str}"
    else:
        badge = "<span class='hc-badge hc-badge-gray'>STANDBY</span>"
        metrics_line = "Model status currently unavailable."

    st.markdown(
        f"""
        <div class="hc-card hc-card-hover" style="height:100%;">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:0.5rem; margin-bottom:0.5rem;">
                <div style="font-family:'Poppins',sans-serif; font-weight:600; font-size:1.02rem; color:{COLORS['text_primary']};">
                    {icon} {title}
                </div>
                {badge}
            </div>
            <p style="font-size:0.87rem; color:{COLORS['text_secondary']}; margin:0 0 0.7rem 0; line-height:1.45;">
                {description}
            </p>
            <div style="
                font-size:0.79rem; color:{COLORS['dark_blue']};
                background-color:{COLORS['light_blue']};
                padding:0.45rem 0.65rem; border-radius:8px;
            ">
                {metrics_line}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
