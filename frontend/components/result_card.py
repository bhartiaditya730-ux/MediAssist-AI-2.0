"""
Reusable Prediction Result Card Component (Light/Dark Theme Aware).
Displays predicted class, statistical screening probability, interpretation,
model metadata, recommendations, and mandatory medical disclaimer.
"""

from datetime import datetime
from typing import Any, Dict
import streamlit as st
from frontend.components.style import get_theme_colors


def render_prediction_result_card(data: Dict[str, Any]) -> None:
    """Render a structured, high-clarity medical AI screening result card."""
    colors = get_theme_colors()
    risk_lvl = data.get("risk_level", "Low")
    predicted = data.get("predicted_disease", "Assessment Complete")
    prob_pct = float(data.get("confidence", 0.0))
    risk_info = data.get("risk_info", "")
    model_ver = data.get("model_version", "N/A")
    info = data.get("information", "")
    disclaimer = data.get(
        "disclaimer",
        "Academic decision-support estimate only. Not a confirmed medical diagnosis.",
    )
    recs = data.get("recommendations", [])
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if risk_lvl == "High":
        border_col = colors["danger"]
        bg_col = colors["danger_bg"]
        fg_col = colors["danger_fg"]
        badge_cls = "hc-badge-red"
        icon = "⚠️"
    elif risk_lvl == "Moderate":
        border_col = colors["warning"]
        bg_col = colors["warning_bg"]
        fg_col = colors["warning_fg"]
        badge_cls = "hc-badge-amber"
        icon = "⚡"
    else:
        border_col = colors["success"]
        bg_col = colors["success_bg"]
        fg_col = colors["success_fg"]
        badge_cls = "hc-badge-green"
        icon = "✅"

    st.markdown("---")
    st.markdown(
        f"""
        <div class="hc-card" style="border-left: 5px solid {border_col};">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.75rem;">
                <div>
                    <div style="font-size:0.76rem; font-weight:600; color:{colors['text_secondary']}; text-transform:uppercase; letter-spacing:0.04em;">
                        Screening Assessment Output
                    </div>
                    <div style="font-size:1.3rem; font-weight:700; color:{colors['text_primary']};">
                        {icon} {predicted}
                    </div>
                </div>
                <span class="hc-badge {badge_cls}">Risk Tier: {risk_lvl}</span>
            </div>
            <div style="
                background-color:{bg_col};
                border-radius:10px;
                padding:0.85rem 1rem;
                margin-bottom:0.85rem;
                color:{fg_col};
                font-size:0.92rem;
                line-height:1.5;
            ">
                <strong>Interpretation:</strong> {risk_info}
            </div>
            <div style="display:flex; flex-wrap:wrap; gap:1.25rem; font-size:0.82rem; color:{colors['text_secondary']};">
                <span><strong>Model:</strong> {model_ver}</span>
                <span><strong>Evaluated At:</strong> {timestamp}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1.2, 1.8])
    with c1:
        st.markdown(
            f"""
            <div class="hc-card" style="height:100%;">
                <div style="font-size:0.78rem; font-weight:600; color:{colors['text_secondary']}; text-transform:uppercase; letter-spacing:0.03em;">
                    Estimated Screening Probability
                </div>
                <div style="font-size:1.9rem; font-weight:700; color:{colors['dark_blue']}; margin:0.25rem 0;">
                    {prob_pct:.1f}%
                </div>
                <div style="font-size:0.8rem; color:{colors['text_secondary']}; line-height:1.45;">
                    Statistical pattern estimate from the trained Scikit-Learn pipeline.
                    Not a calibrated clinical diagnostic score or medical diagnosis.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(min(max(prob_pct / 100.0, 0.0), 1.0))

    with c2:
        with st.container():
            st.markdown("#### Recommended Next Steps")
            if recs:
                for rec in recs:
                    st.markdown(f"- {rec}")
            else:
                st.markdown("- Review these screening findings with a qualified healthcare professional.")
            if info:
                st.caption(info)
            st.caption("Tip: Adjust any input values in the form above and re-submit to run another screening.")

    st.warning(f"**Medical Disclaimer:** {disclaimer}")
