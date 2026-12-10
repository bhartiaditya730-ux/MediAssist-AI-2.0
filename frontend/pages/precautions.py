"""
Health Precautions Module
Modern preventive care cards backed by MySQL (/api/precautions/search).
"""

import streamlit as st
from frontend.components import (
    inject_global_css,
    render_sidebar,
    render_page_header,
    api_get,
    COLORS,
)

st.set_page_config(
    page_title="Health Precautions | MediAssist AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="precautions")

render_page_header(
    title="Health Precautions & Preventive Care",
    subtitle="Explore preventive healthcare guidelines organized by clinical and lifestyle category.",
    badge_text="Preventive Guidance",
    badge_tone="green",
)

c1, c2 = st.columns([2, 1.2])
with c1:
    keyword = st.text_input("Search precautions", placeholder="Filter by keyword (e.g., hygiene, hydration, screening)...")
with c2:
    category = st.selectbox(
        "Category",
        ["All", "General", "Infectious Diseases", "Chronic Diseases", "Mental Health", "Lifestyle"],
    )

params = {"category": category} if category != "All" else None
with st.spinner("Loading precautions..."):
    ok, precautions, err_msg = api_get("/api/precautions/search", params=params, timeout=10)

if not ok:
    st.error(err_msg or "Failed to load precautions.")
elif not precautions:
    st.info("No precautions found for the selected category.")
else:
    if keyword and keyword.strip():
        kw = keyword.strip().lower()
        precautions = [
            p for p in precautions
            if kw in (p.get("title", "") + " " + p.get("description", "") + " " + p.get("details", "")).lower()
        ]

    if not precautions:
        st.info("No precautions match your keyword filter.")
    else:
        st.success(f"Showing {len(precautions)} precaution(s).")
        for idx in range(0, len(precautions), 2):
            c_l, c_r = st.columns(2)
            for col, item in zip((c_l, c_r), precautions[idx : idx + 2]):
                with col:
                    details = item.get("details", "")
                    details_html = (
                        f"<div style='margin-top:0.5rem; font-size:0.82rem; color:{COLORS['dark_blue']}; "
                        f"background-color:{COLORS['light_blue']}; padding:0.45rem 0.65rem; border-radius:8px;'>"
                        f"<strong>Actionable Tip:</strong> {details}</div>"
                        if details
                        else ""
                    )
                    st.markdown(
                        f"""
                        <div class="hc-card hc-card-hover" style="height:100%;">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.45rem;">
                                <strong style="font-size:1.02rem; color:{COLORS['text_primary']};">🛡️ {item.get('title', 'Untitled')}</strong>
                                <span class="hc-badge hc-badge-green">{item.get('category', 'General')}</span>
                            </div>
                            <p style="font-size:0.87rem; color:{COLORS['text_secondary']}; margin:0;">
                                {item.get('description', 'N/A')}
                            </p>
                            {details_html}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

st.markdown("---")
st.info("These precautions are general preventive guidelines and do not replace professional medical advice.")
