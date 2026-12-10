"""
Smart Hospital Finder Page (Task 3)
Extends hospital directory with multi-filter search, disease-to-specialty navigation
suggestions, emergency service filtering, demo-vs-verified rating distinction, and
optional Haversine distance search.
"""

import pandas as pd
import plotly.express as px
import streamlit as st
from frontend.components import (
    COLORS,
    api_get,
    inject_global_css,
    render_empty_state,
    render_page_header,
    render_sidebar,
)

st.set_page_config(
    page_title="Smart Hospital Finder | MediAssist AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="hospitals")

render_page_header(
    title="Smart Hospital Finder Directory",
    subtitle="Multi-filter hospital search with disease-to-specialty navigation suggestions and emergency service filtering.",
    badge_text="Smart Directory",
    badge_tone="amber",
)

st.error(
    "🚨 **Emergency Notice:** For life-threatening emergencies, contact local emergency services immediately. "
    "This directory does not confirm real-time emergency capacity or 24/7 availability."
)

# ==============================================================================
# 1. DISEASE-TO-SPECIALTY NAVIGATION HELPER
# ==============================================================================
ok_sp, sp_data, _ = api_get("/api/hospitals/specialties", timeout=5)
mappings = sp_data.get("mappings", []) if ok_sp and isinstance(sp_data, dict) else []

with st.expander("🧭 Need help choosing a specialty? (Disease-to-Specialty Navigation Guide)", expanded=False):
    if mappings:
        topic_names = ["None (Choose manually)"] + [m["topic"] for m in mappings]
        chosen_topic = st.selectbox("Select a health topic", topic_names, key="hosp_topic_sel")
        if chosen_topic != "None (Choose manually)":
            match = next(m for m in mappings if m["topic"] == chosen_topic)
            st.info(
                f"**Suggested Specialty:** `{match['suggested_specialty']}`  \n"
                f"{match['notes']}  \n"
                f"*{sp_data.get('disclaimer', '')}*"
            )
            if st.button(f"Apply '{match['suggested_specialty']}' to Specialty Filter", key="apply_spec_btn"):
                st.session_state["hosp_prefill_specialty"] = match["suggested_specialty"]
                st.rerun()

# ==============================================================================
# 2. MULTI-FILTER SMART SEARCH FORM
# ==============================================================================
prefill_spec = st.session_state.pop("hosp_prefill_specialty", "")

with st.form("smart_hospital_search_form"):
    st.markdown("### Search & Filter Hospitals")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        hosp_name = st.text_input("Hospital Name", placeholder="e.g., City General")
    with c2:
        city = st.text_input("City", placeholder="e.g., New York (leave blank for all)")
    with c3:
        area = st.text_input("Area / Locality", placeholder="e.g., Downtown")
    with c4:
        pin_code = st.text_input("PIN / ZIP Code", placeholder="e.g., 10001")

    c5, c6, c7, c8 = st.columns(4)
    with c5:
        specialty = st.text_input("Specialty", value=prefill_spec, placeholder="e.g., Cardiology, Pediatrics")
    with c6:
        emerg_opt = st.selectbox(
            "Emergency Services Flag",
            ["Any", "Confirmed Flagged", "Not Listed / Unknown"],
        )
    with c7:
        verif_opt = st.selectbox(
            "Verification Status",
            ["all", "demo_unverified", "verified"],
            format_func=lambda v: {"all": "All Listings", "demo_unverified": "Demo / Unverified Only", "verified": "Verified Only"}[v],
        )
    with c8:
        hosp_type = st.text_input("Hospital Type (optional)", placeholder="e.g., Multi-specialty")

    with st.expander("📍 Optional Geographical Distance Search (Haversine Radius)", expanded=False):
        st.caption(
            "Enter coordinates manually (or from browser geolocation) to compute Haversine distance. "
            "Note: Seeded demo records without verified coordinates are excluded when a radius filter is active."
        )
        g1, g2, g3 = st.columns(3)
        with g1:
            use_geo = st.checkbox("Enable Distance / Radius Filter", value=False)
        with g2:
            user_lat = st.number_input("Your Latitude", min_value=-90.0, max_value=90.0, value=40.7128, format="%.4f")
        with g3:
            user_lon = st.number_input("Your Longitude", min_value=-180.0, max_value=180.0, value=-74.0060, format="%.4f")
        radius_km = st.selectbox("Search Radius (km)", [5, 10, 25, 50], index=2)

    submitted = st.form_submit_button("🔍 Search Hospitals", type="primary", width="stretch")

# Load results on submit or initial browse
params = {"limit": 50, "offset": 0}
if hosp_name.strip():
    params["name"] = hosp_name.strip()
if city.strip():
    params["city"] = city.strip()
if area.strip():
    params["area"] = area.strip()
if pin_code.strip():
    params["pin_code"] = pin_code.strip()
if specialty.strip():
    params["specialty"] = specialty.strip()
if hosp_type.strip():
    params["hospital_type"] = hosp_type.strip()
if emerg_opt == "Confirmed Flagged":
    params["emergency_services"] = True
elif emerg_opt == "Not Listed / Unknown":
    params["emergency_services"] = False
if verif_opt != "all":
    params["verification_status"] = verif_opt
if use_geo:
    params["user_lat"] = user_lat
    params["user_lon"] = user_lon
    params["radius_km"] = radius_km

with st.spinner("Searching hospital directory..."):
    ok, hospitals, err_msg = api_get("/api/hospitals/search", params=params, timeout=10)

if not ok:
    st.error(err_msg or "Failed to search hospitals.")
elif not hospitals:
    render_empty_state("No Matching Hospitals", "No hospitals matched your selected filters. Try broadening your city, specialty, or radius criteria.", icon="🏥")
else:
    st.success(f"Found {len(hospitals)} active hospital listing(s).")

    # Summary Plotly chart by City
    df_h = pd.DataFrame(hospitals)
    if "city" in df_h.columns and not df_h.empty:
        city_counts = df_h["city"].value_counts().reset_index()
        city_counts.columns = ["City", "Hospitals"]
        fig = px.bar(
            city_counts,
            x="City",
            y="Hospitals",
            title="Matching Hospital Listings by City",
            color_discrete_sequence=[COLORS["primary"]],
        )
        fig.update_layout(height=250, margin=dict(l=12, r=12, t=36, b=12), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")

    for idx in range(0, len(hospitals), 2):
        c_l, c_r = st.columns(2)
        for col, hosp in zip((c_l, c_r), hospitals[idx : idx + 2]):
            with col:
                is_demo = hosp.get("is_demo", True)
                verif_badge = (
                    "<span class='hc-badge hc-badge-amber'>DEMO DATA (UNVERIFIED)</span>"
                    if is_demo or hosp.get("verification_status") != "verified"
                    else "<span class='hc-badge hc-badge-green'>VERIFIED</span>"
                )
                emerg_flag = hosp.get("emergency_services")
                if emerg_flag is True:
                    emerg_badge = "<span class='hc-badge hc-badge-blue'>Emergency Flagged (Not 24/7 Guarantee)</span>"
                else:
                    emerg_badge = "<span class='hc-badge hc-badge-gray'>Emergency Not Listed</span>"

                rating_val = hosp.get("rating")
                if rating_val is not None:
                    rating_txt = (
                        f"{rating_val:.1f} ★ (Demo Rating — not a verified review)"
                        if hosp.get("rating_is_demo", True)
                        else f"{rating_val:.1f} ★ (Verified)"
                    )
                else:
                    rating_txt = "Rating unavailable"

                dist_txt = (
                    f"<br><strong>Distance:</strong> {hosp['distance_km']} km"
                    if hosp.get("distance_km") is not None
                    else ""
                )

                st.markdown(
                    f"""
                    <div class="hc-card hc-card-hover" style="height:100%;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.5rem;">
                            <strong style="font-size:1.05rem; color:{COLORS['text_primary']};">🏥 {hosp.get('name', 'Unknown')}</strong>
                            <div style="display:flex; gap:0.35rem; flex-wrap:wrap;">{verif_badge}{emerg_badge}</div>
                        </div>
                        <p style="font-size:0.86rem; color:{COLORS['text_secondary']}; margin:0 0 0.45rem 0; line-height:1.45;">
                            <strong>Address:</strong> {hosp.get('address', 'N/A')}, {hosp.get('area', '')} {hosp.get('city', '')} {hosp.get('state', '')} {hosp.get('pin_code', '')}<br>
                            <strong>Contact:</strong> {hosp.get('contact') or 'N/A'}<br>
                            <strong>Specialties:</strong> {hosp.get('specialties') or 'Not specified'}<br>
                            <strong>Rating:</strong> {rating_txt}{dist_txt}
                        </p>
                        <div style="font-size:0.78rem; color:{COLORS['dark_blue']};">
                            {('Source: ' + hosp['source_name']) if hosp.get('source_name') else ''}
                            {(' | Web: ' + hosp['website']) if hosp.get('website') else ''}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

st.markdown("---")
st.warning(
    "**Demo & Verification Notice:** Existing sample hospital entries are academic demonstration data "
    "(`demo_unverified`), not verified medical providers. In a medical emergency, contact local emergency services immediately."
)
