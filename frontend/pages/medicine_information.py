"""
Medicine Information Module
Modern educational medicine cards backed by MySQL (/api/medicines/search).
No prescriptions or dosage recommendations are provided.
"""

from typing import Any, Dict
import streamlit as st
from frontend.components import (
    inject_global_css,
    render_sidebar,
    render_page_header,
    api_get,
    COLORS,
)

st.set_page_config(
    page_title="Medicine Information | MediAssist AI",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="medicine")

render_page_header(
    title="Medicine Information Directory",
    subtitle="Verified educational medicine reference from the application database. No prescriptions or dosages.",
    badge_text="Educational Only",
    badge_tone="blue",
)


@st.dialog("Medicine Details")
def show_medicine_dialog(med: Dict[str, Any]) -> None:
    st.markdown(f"### 💊 {med.get('medicine_name', 'Unknown')}")
    st.markdown(f"**Purpose:** {med.get('purpose', 'N/A')}")
    st.markdown("**General Educational Information:**")
    st.write(med.get("general_info", "N/A"))
    warnings = med.get("warnings", "")
    if warnings:
        st.warning(f"**Warnings:** {warnings}")
    st.info("Educational reference only. Never self-medicate; consult a licensed doctor or pharmacist.")


with st.form("medicine_filter_form"):
    c1, c2 = st.columns([2.2, 1])
    with c1:
        search_query = st.text_input(
            "Search by medicine name",
            placeholder="Enter medicine name or leave blank to browse all",
        )
    with c2:
        st.markdown("<div style='height:1.7rem;'></div>", unsafe_allow_html=True)
        st.form_submit_button("🔍 Search Medicines", type="primary", width="stretch")

params = {"medicine_name": search_query.strip()} if search_query and search_query.strip() else None
with st.spinner("Loading medicine database..."):
    ok, medicines, err_msg = api_get("/api/medicines/search", params=params, timeout=10)

if not ok:
    st.error(err_msg or "Failed to load medicine information.")
elif not medicines:
    st.info("No medicines found matching your search.")
else:
    # Category / Purpose filter derived strictly from actual DB records
    purposes = sorted({m.get("purpose", "General") for m in medicines if m.get("purpose")})
    selected_purpose = st.selectbox("Filter by Purpose / Category", ["All"] + purposes, key="med_purpose_filter")
    filtered = medicines if selected_purpose == "All" else [m for m in medicines if m.get("purpose") == selected_purpose]

    st.success(f"Showing {len(filtered)} medicine record(s).")

    for idx in range(0, len(filtered), 2):
        c_l, c_r = st.columns(2)
        for col, med in zip((c_l, c_r), filtered[idx : idx + 2]):
            with col:
                warnings = med.get("warnings", "")
                warn_html = (
                    f"<div style='background-color:{COLORS['warning_bg']}; color:#92400E; "
                    f"padding:0.45rem 0.65rem; border-radius:8px; font-size:0.8rem; margin-top:0.55rem;'>"
                    f"<strong>Warning:</strong> {warnings}</div>"
                    if warnings
                    else ""
                )
                st.markdown(
                    f"""
                    <div class="hc-card hc-card-hover">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem;">
                            <strong style="font-size:1.05rem; color:{COLORS['text_primary']};">💊 {med.get('medicine_name', 'Unknown')}</strong>
                            <span class="hc-badge hc-badge-blue">{med.get('purpose', 'General')}</span>
                        </div>
                        <p style="font-size:0.86rem; color:{COLORS['text_secondary']}; margin:0;">
                            {med.get('general_info', 'N/A')}
                        </p>
                        {warn_html}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("View Details", key=f"med_btn_{med.get('medicine_id', idx)}", width="stretch"):
                    show_medicine_dialog(med)

st.markdown("---")
st.warning(
    "**Important:** This information is for educational purposes only and does not provide prescriptions or dosage advice. "
    "Always consult a qualified healthcare professional before taking any medication."
)
