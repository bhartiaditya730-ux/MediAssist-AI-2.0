"""
Wellness Guidance Module
Modern wellness cards organized by Nutrition, Physical Activity, Sleep, Stress, and General Wellness,
backed by MySQL (/api/wellness/search).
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
    page_title="Wellness Guidance | MediAssist AI",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="wellness")

render_page_header(
    title="Wellness & Lifestyle Guidance",
    subtitle="Evidence-aligned daily habits across nutrition, physical activity, sleep, and stress management.",
    badge_text="Healthy Living",
    badge_tone="green",
)

c1, c2 = st.columns([2, 1.2])
with c1:
    keyword = st.text_input("Search wellness guidance", placeholder="Search nutrition, exercise, sleep, stress...")
with c2:
    category = st.selectbox(
        "Wellness Category",
        ["All", "Exercise", "Diet", "Sleep", "Stress Management", "General"],
    )

params = {"category": category} if category != "All" else None
with st.spinner("Loading wellness guidance..."):
    ok, wellness_items, err_msg = api_get("/api/wellness/search", params=params, timeout=10)

if not ok:
    st.error(err_msg or "Failed to load wellness guidance.")
elif not wellness_items:
    st.info("No wellness guidance found for the selected category.")
else:
    if keyword and keyword.strip():
        kw = keyword.strip().lower()
        wellness_items = [
            w for w in wellness_items
            if kw in (w.get("title", "") + " " + w.get("description", "") + " " + w.get("tips", "")).lower()
        ]

    if not wellness_items:
        st.info("No wellness items match your keyword filter.")
    else:
        st.success(f"Showing {len(wellness_items)} wellness recommendation(s).")
        for idx in range(0, len(wellness_items), 2):
            c_l, c_r = st.columns(2)
            for col, item in zip((c_l, c_r), wellness_items[idx : idx + 2]):
                with col:
                    tips = item.get("tips", "")
                    tips_html = (
                        f"<div style='margin-top:0.5rem; font-size:0.82rem; color:{COLORS['dark_blue']}; "
                        f"background-color:{COLORS['light_blue']}; padding:0.45rem 0.65rem; border-radius:8px;'>"
                        f"<strong>Practical Tips:</strong> {tips}</div>"
                        if tips
                        else ""
                    )
                    st.markdown(
                        f"""
                        <div class="hc-card hc-card-hover" style="height:100%;">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.45rem;">
                                <strong style="font-size:1.02rem; color:{COLORS['text_primary']};">🌿 {item.get('title', 'Untitled')}</strong>
                                <span class="hc-badge hc-badge-blue">{item.get('category', 'General')}</span>
                            </div>
                            <p style="font-size:0.87rem; color:{COLORS['text_secondary']}; margin:0;">
                                {item.get('description', 'N/A')}
                            </p>
                            {tips_html}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

st.markdown("---")
st.warning(
    "**Important:** These are general wellness suggestions, not personalized medical exercise or diet plans. "
    "Consult a qualified healthcare professional before starting any new fitness or dietary regimen."
)
