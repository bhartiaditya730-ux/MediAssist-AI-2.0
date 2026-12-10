"""
Patient Dashboard Module
Displays real MySQL-backed Profile, Health Records, Prediction History,
interactive Plotly analytics, date/condition filters, and CSV downloads.
"""

from datetime import datetime
import pandas as pd
import streamlit as st
from frontend.components import (
    inject_global_css,
    render_sidebar,
    safe_page_link,
    render_page_header,
    render_metric_card,
    render_empty_state,
    plot_prediction_distribution_chart,
    plot_prediction_timeline_chart,
    plot_health_records_trend_chart,
    api_get,
    COLORS,
)

st.set_page_config(
    page_title="Patient Dashboard | MediAssist AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="dashboard")

render_page_header(
    title="Patient Dashboard & Records",
    subtitle="Review your profile, saved health intake records, and AI screening history.",
    badge_text="MySQL Synced",
    badge_tone="blue",
)

if not st.session_state.get("user_id"):
    st.error("Please sign in first to access your patient dashboard.")
    safe_page_link("pages/login.py", label="Sign In", icon="🔑")
    st.stop()

user_id = st.session_state.user_id

# Load real backend data
ok_u, user_data, err_u = api_get(f"/api/users/{user_id}", timeout=10)
ok_h, health_records, err_h = api_get(f"/api/health/records/{user_id}", timeout=10)
ok_p, predictions, err_p = api_get(f"/api/prediction/history/{user_id}", timeout=10)

health_records = health_records if ok_h and isinstance(health_records, list) else []
predictions = predictions if ok_p and isinstance(predictions, list) else []

# Top KPI Summary Row
k1, k2, k3, k4 = st.columns(4)
with k1:
    render_metric_card(
        label="Patient Name",
        value=user_data.get("name", st.session_state.get("user_name", "Patient")) if ok_u else "N/A",
        subtitle=f"Account ID: #{user_id}",
        icon="👤",
    )
with k2:
    render_metric_card(
        label="Health Records",
        value=str(len(health_records)),
        subtitle="Submitted intake logs",
        icon="📋",
        accent_bg="#ECFDF5",
        accent_fg="#065F46",
    )
with k3:
    render_metric_card(
        label="Total Screenings",
        value=str(len(predictions)),
        subtitle="AI predictions recorded",
        icon="🩺",
    )
with k4:
    latest_str = predictions[0].get("predicted_disease", "None") if predictions else "None"
    render_metric_card(
        label="Latest Result",
        value=latest_str if len(latest_str) <= 18 else latest_str[:16] + "…",
        subtitle=predictions[0].get("created_at", "") if predictions else "No screenings yet",
        icon="🕒",
        accent_bg="#FFFBEB",
        accent_fg="#92400E",
    )

st.markdown("")

tab_profile, tab_health, tab_preds, tab_doctors = st.tabs([
    "👤 Patient Profile",
    "📋 Health Information",
    "📊 Prediction History & Analytics",
    "🤝 My Doctors & Consultations",
])

# ==============================================================================
# TAB 1: PATIENT PROFILE
# ==============================================================================
with tab_profile:
    if ok_u and isinstance(user_data, dict):
        st.markdown(
            f"""
            <div class="hc-card">
                <div style="display:flex; align-items:center; gap:1rem; margin-bottom:1rem;">
                    <div style="
                        width:54px; height:54px; border-radius:14px;
                        background-color:{COLORS['light_blue']}; color:{COLORS['dark_blue']};
                        display:flex; align-items:center; justify-content:center;
                        font-size:1.6rem; font-weight:700;
                    ">👤</div>
                    <div>
                        <h3 style="margin:0;">{user_data.get('name', 'N/A')}</h3>
                        <span style="color:{COLORS['text_secondary']}; font-size:0.9rem;">{user_data.get('email', 'N/A')}</span>
                    </div>
                </div>
                <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap:1rem; padding-top:0.75rem; border-top:1px solid {COLORS['border']};">
                    <div>
                        <div style="font-size:0.78rem; color:{COLORS['text_secondary']}; font-weight:600;">PATIENT ID</div>
                        <div style="font-size:1rem; font-weight:600;">#{user_data.get('user_id', 'N/A')}</div>
                    </div>
                    <div>
                        <div style="font-size:0.78rem; color:{COLORS['text_secondary']}; font-weight:600;">REGISTERED AT</div>
                        <div style="font-size:1rem; font-weight:600;">{user_data.get('created_at', 'N/A')}</div>
                    </div>
                    <div>
                        <div style="font-size:0.78rem; color:{COLORS['text_secondary']}; font-weight:600;">HEALTH RECORDS</div>
                        <div style="font-size:1rem; font-weight:600;">{len(health_records)}</div>
                    </div>
                    <div>
                        <div style="font-size:0.78rem; color:{COLORS['text_secondary']}; font-weight:600;">SCREENINGS RUN</div>
                        <div style="font-size:1rem; font-weight:600;">{len(predictions)}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.error(err_u or "Failed to load profile information.")

# ==============================================================================
# TAB 2: HEALTH RECORDS
# ==============================================================================
with tab_health:
    if not ok_h:
        st.error(err_h or "Failed to load health records.")
    elif not health_records:
        st.info("No health records found. Add your health details on the Health Information page.")
        safe_page_link("pages/health_information.py", label="Add Health Information", icon="📋")
    else:
        df_h = pd.DataFrame(health_records)
        c1, c2 = st.columns([2, 1])
        with c1:
            sev_filter = st.selectbox(
                "Filter by Symptom Severity",
                ["All"] + sorted(df_h["severity"].dropna().unique().tolist()),
                key="dash_sev_filter",
            )
        with c2:
            csv_h = df_h.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download Health Records (CSV)",
                data=csv_h,
                file_name=f"health_records_user_{user_id}.csv",
                mime="text/csv",
                width="stretch",
            )

        filtered_h = (
            health_records
            if sev_filter == "All"
            else [r for r in health_records if r.get("severity") == sev_filter]
        )

        if len(health_records) >= 2:
            st.markdown("#### Health Intake Symptom Trend")
            plot_health_records_trend_chart(health_records)

        for record in filtered_h:
            with st.expander(f"📋 Record #{record.get('record_id', '')} — {record.get('created_at', 'Unknown date')} ({record.get('severity', 'N/A')})"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"**Age:** {record.get('age', 'N/A')}")
                    st.markdown(f"**Gender:** {record.get('gender', 'N/A')}")
                with col2:
                    st.markdown(f"**Severity:** {record.get('severity', 'N/A')}")
                    st.markdown(f"**Duration:** {record.get('duration', 'N/A')}")
                with col3:
                    st.markdown(f"**Smoking:** {record.get('smoking', 'N/A') or 'N/A'}")
                    st.markdown(f"**Exercise:** {record.get('exercise', 'N/A') or 'N/A'}")

                st.markdown(f"**Symptoms:** {', '.join(record.get('symptoms', [])) or 'None listed'}")
                st.markdown(f"**Medical History:** {record.get('medical_history') or 'None'}")
                st.markdown(f"**Current Medications:** {record.get('current_medications') or 'None'}")

# ==============================================================================
# TAB 3: PREDICTION HISTORY & INTERACTIVE CHARTS
# ==============================================================================
with tab_preds:
    if not ok_p:
        st.error(err_p or "Failed to load prediction history.")
    elif not predictions:
        st.info("No predictions recorded yet. Run any validated model on the Disease Prediction page.")
        safe_page_link("pages/disease_prediction.py", label="Go to Disease Prediction", icon="🩺")
    else:
        df_p = pd.DataFrame(predictions).copy()
        df_p["created_dt"] = pd.to_datetime(df_p["created_at"], errors="coerce")

        # Filters & CSV Download
        f1, f2, f3 = st.columns([1.4, 1.4, 1])
        with f1:
            diseases = ["All"] + sorted(df_p["predicted_disease"].dropna().unique().tolist())
            selected_disease = st.selectbox("Filter by Predicted Outcome", diseases, key="dash_pred_filter")
        with f2:
            valid_dates = df_p["created_dt"].dropna()
            if not valid_dates.empty:
                min_d = valid_dates.min().date()
                max_d = valid_dates.max().date()
                date_range = st.date_input("Filter by Date Range", value=(min_d, max_d), min_value=min_d, max_value=max_d, key="dash_date_range")
            else:
                date_range = None
        with f3:
            csv_p = df_p.drop(columns=["created_dt"]).to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download History (CSV)",
                data=csv_p,
                file_name=f"prediction_history_user_{user_id}.csv",
                mime="text/csv",
                width="stretch",
            )

        filtered_df = df_p.copy()
        if selected_disease != "All":
            filtered_df = filtered_df[filtered_df["predicted_disease"] == selected_disease]
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_d, end_d = date_range
            filtered_df = filtered_df[
                (filtered_df["created_dt"].dt.date >= start_d)
                & (filtered_df["created_dt"].dt.date <= end_d)
            ]

        filtered_records = filtered_df.drop(columns=["created_dt"]).to_dict("records")

        # Interactive Plotly Charts
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown("#### Outcome Distribution")
            plot_prediction_distribution_chart(filtered_records)
        with c_right:
            st.markdown("#### Probability Trend Over Time")
            plot_prediction_timeline_chart(filtered_records)

        st.markdown("#### Prediction History Table")
        display_cols = [c for c in ["history_id", "predicted_disease", "confidence", "model_version", "created_at", "risk_info"] if c in filtered_df.columns]
        st.dataframe(
            filtered_df[display_cols].rename(
                columns={
                    "history_id": "ID",
                    "predicted_disease": "Assessment",
                    "confidence": "Probability (%)",
                    "model_version": "Model",
                    "created_at": "Timestamp",
                    "risk_info": "Interpretation",
                }
            ),
            width="stretch",
            hide_index=True,
        )

# ==============================================================================
# TAB 4: MY DOCTORS & CONSULTATIONS
# ==============================================================================
with tab_doctors:
    ok_dr, dr_rows, _ = api_get("/api/patient/doctor-requests", timeout=8)
    ok_co, co_rows, _ = api_get("/api/patient/consultations", timeout=8)
    dr_rows = dr_rows if ok_dr and isinstance(dr_rows, list) else []
    co_rows = co_rows if ok_co and isinstance(co_rows, list) else []

    d_col, c_col = st.columns(2)
    with d_col:
        st.markdown("#### Doctor Connections & Consent")
        if not dr_rows:
            render_empty_state("No Doctor Requests", "Doctor assignment requests and consent statuses will appear here.", icon="🤝")
        else:
            for dr in dr_rows[:6]:
                st.markdown(
                    f"<div class='hc-card' style='padding:0.85rem 1rem;'>"
                    f"<strong>Dr. {dr.get('doctor_name', 'Doctor')}</strong> ({dr.get('specialization', 'General')})<br>"
                    f"<span style='font-size:0.82rem; color:{COLORS['text_secondary']};'>"
                    f"Assignment: {dr.get('assignment_status', 'N/A')} &bull; Consent: {dr.get('consent_status', 'N/A')}</span></div>",
                    unsafe_allow_html=True,
                )
        safe_page_link("pages/patient_doctor_requests.py", label="Manage Doctor Consent", icon="🤝")
    with c_col:
        st.markdown("#### Consultation Notes")
        if not co_rows:
            render_empty_state("No Consultation Notes", "Doctor-authored notes will appear here after an approved consultation.", icon="📝")
        else:
            for cn in co_rows[:6]:
                st.markdown(
                    f"<div class='hc-card' style='padding:0.85rem 1rem;'>"
                    f"<strong>{cn.get('diagnosis_summary', 'Consultation')}</strong><br>"
                    f"<span style='font-size:0.82rem; color:{COLORS['text_secondary']};'>"
                    f"Dr. {cn.get('doctor_name', 'Doctor')} &bull; {cn.get('created_at', '')}</span><br>"
                    f"<span style='font-size:0.85rem;'>{cn.get('clinical_notes', '')}</span></div>",
                    unsafe_allow_html=True,
                )
