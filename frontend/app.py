"""
Home Dashboard & Main Application Entry Point
AI-Based Healthcare Assistance and Disease Prediction System
"""

from datetime import datetime
import streamlit as st
from frontend.components import (
    inject_global_css,
    render_sidebar,
    safe_page_link,
    render_page_header,
    render_metric_card,
    render_empty_state,
    render_model_overview_card,
    plot_model_metrics_chart,
    plot_prediction_timeline_chart,
    plot_health_records_trend_chart,
    api_get,
    get_models_status,
)
from frontend.components.style import get_theme_colors


def _compute_profile_completion(user_name: str, health_records: list) -> tuple[int, str]:
    """Compute profile completion percentage from real user and latest health record fields."""
    latest = health_records[0] if health_records else {}
    checks = [
        bool(user_name),
        bool(latest.get("age")),
        bool(latest.get("gender")),
        bool(latest.get("symptoms")),
        bool(latest.get("severity")),
        bool(latest.get("medical_history") or latest.get("current_medications")),
    ]
    pct = int(round((sum(checks) / len(checks)) * 100))
    status = "Complete" if pct == 100 else ("In Progress" if pct >= 50 else "Needs Intake")
    return pct, status


def render_home_dashboard() -> None:
    """Render the main Healthcare SaaS Home Dashboard using live backend data."""
    inject_global_css()
    render_sidebar(active_page="home")
    colors = get_theme_colors()

    user_id = st.session_state.get("user_id")
    user_name = st.session_state.get("user_name")
    user_role = st.session_state.get("user_role") or "patient"
    today_str = datetime.now().strftime("%A, %d %b %Y")

    backend_ok, models_data = get_models_status()
    active_models = {k: v for k, v in models_data.items() if v.get("loaded")}

    greeting = f"Welcome back, {user_name}" if user_id and user_name else "Welcome to MediAssist AI"
    badge_text = "🟢 Backend & ML Online" if backend_ok else "🔴 Backend Offline"
    badge_tone = "green" if backend_ok else "red"

    render_page_header(
        title=greeting,
        subtitle=f"{today_str} • AI-Based Healthcare Assistance & Disease Prediction Portal",
        badge_text=badge_text,
        badge_tone=badge_tone,
    )

    # Fetch real user statistics if logged in (never fake statistics)
    health_records = []
    predictions = []
    doctor_requests = []
    consultations = []
    if user_id and user_role == "patient":
        ok_h, h_data, _ = api_get(f"/api/health/records/{user_id}", timeout=6)
        if ok_h and isinstance(h_data, list):
            health_records = h_data
        ok_p, p_data, _ = api_get(f"/api/prediction/history/{user_id}", timeout=6)
        if ok_p and isinstance(p_data, list):
            predictions = p_data
        ok_dr, dr_data, _ = api_get("/api/patient/doctor-requests", timeout=6)
        if ok_dr and isinstance(dr_data, list):
            doctor_requests = dr_data
        ok_co, co_data, _ = api_get("/api/patient/consultations", timeout=6)
        if ok_co and isinstance(co_data, list):
            consultations = co_data

    active_doctors = [
        d for d in doctor_requests
        if d.get("assignment_status") == "approved" and d.get("consent_status") == "approved"
    ]
    prof_pct, prof_status = _compute_profile_completion(user_name or "", health_records)

    # Top KPI Row
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_metric_card(
            label="Active ML Models",
            value=str(len(active_models)) if backend_ok else "0",
            subtitle="Validated Scikit-Learn pipelines",
            icon="🧠",
        )
    with k2:
        render_metric_card(
            label="Health Records",
            value=str(len(health_records)) if user_id else "Sign In",
            subtitle=f"Profile: {prof_pct}% ({prof_status})" if user_id else "Login to view records",
            icon="📋",
            accent_bg=colors["success_bg"],
            accent_fg=colors["success_fg"],
        )
    with k3:
        render_metric_card(
            label="Total Predictions",
            value=str(len(predictions)) if user_id else "Sign In",
            subtitle="Recorded screenings" if user_id else "Login to track screenings",
            icon="🩺",
            accent_bg=colors["light_blue"],
            accent_fg=colors["dark_blue"],
        )
    with k4:
        latest_pred = predictions[0].get("predicted_disease", "None") if predictions else ("No screenings yet" if user_id else "Guest Mode")
        latest_sub = f"Date: {predictions[0].get('created_at', '')}" if predictions else "Run a screening module"
        render_metric_card(
            label="Latest Assessment",
            value=latest_pred if len(latest_pred) <= 16 else latest_pred[:14] + "…",
            subtitle=latest_sub,
            icon="📌",
            accent_bg=colors["warning_bg"],
            accent_fg=colors["warning_fg"],
        )
    with k5:
        render_metric_card(
            label="Active Doctors",
            value=str(len(active_doctors)) if user_id else "Sign In",
            subtitle=f"{len(consultations)} consultation notes" if user_id else "Consented care links",
            icon="🤝",
            accent_bg=colors["light_blue"],
            accent_fg=colors["dark_blue"],
        )

    st.markdown("")

    # Quick Action Cards
    st.markdown("### Quick Actions")
    qa1, qa2, qa3, qa4 = st.columns(4)
    with qa1:
        st.markdown(
            f"<div class='hc-card hc-card-hover'><strong>🩺 Disease Screening</strong><br>"
            f"<span style='font-size:0.84rem;color:{colors['text_secondary']};'>Run Heart, Diabetes, Liver, Kidney, or NHANES models.</span></div>",
            unsafe_allow_html=True,
        )
        safe_page_link("pages/disease_prediction.py", label="Open Disease Prediction", icon="➡️", width="stretch")
    with qa2:
        st.markdown(
            f"<div class='hc-card hc-card-hover'><strong>🔬 Blood Cell Analysis</strong><br>"
            f"<span style='font-size:0.84rem;color:{colors['text_secondary']};'>8-class CNN/ResNet18 microscopy &amp; Grad-CAM maps.</span></div>",
            unsafe_allow_html=True,
        )
        safe_page_link("pages/advanced_blood_cell_classification.py", label="Open Blood Cell AI", icon="➡️", width="stretch")
    with qa3:
        st.markdown(
            f"<div class='hc-card hc-card-hover'><strong>🤖 AI Health Chatbot</strong><br>"
            f"<span style='font-size:0.84rem;color:{colors['text_secondary']};'>Ask Gemini + FAISS RAG grounded health questions.</span></div>",
            unsafe_allow_html=True,
        )
        safe_page_link("pages/ai_chatbot.py", label="Open AI Chatbot", icon="➡️", width="stretch")
    with qa4:
        st.markdown(
            f"<div class='hc-card hc-card-hover'><strong>👨‍⚕️ Doctor Directory</strong><br>"
            f"<span style='font-size:0.84rem;color:{colors['text_secondary']};'>Browse verified doctors &amp; manage consent requests.</span></div>",
            unsafe_allow_html=True,
        )
        safe_page_link("pages/patient_doctor_requests.py", label="View Doctors & Consent", icon="➡️", width="stretch")

    qa5, qa6, qa7, qa8 = st.columns(4)
    with qa5:
        st.markdown(
            f"<div class='hc-card hc-card-hover'><strong>📋 Health Intake</strong><br>"
            f"<span style='font-size:0.84rem;color:{colors['text_secondary']};'>Log symptoms, medical history, and lifestyle factors.</span></div>",
            unsafe_allow_html=True,
        )
        safe_page_link("pages/health_information.py", label="Update Health Info", icon="➡️", width="stretch")
    with qa6:
        st.markdown(
            f"<div class='hc-card hc-card-hover'><strong>🏥 Hospital Finder</strong><br>"
            f"<span style='font-size:0.84rem;color:{colors['text_secondary']};'>Find hospitals by city, area, PIN code, or specialty.</span></div>",
            unsafe_allow_html=True,
        )
        safe_page_link("pages/hospitals.py", label="Search Hospitals", icon="➡️", width="stretch")
    with qa7:
        st.markdown(
            f"<div class='hc-card hc-card-hover'><strong>💊 Medicine &amp; Care</strong><br>"
            f"<span style='font-size:0.84rem;color:{colors['text_secondary']};'>Search educational medicine info and precautions.</span></div>",
            unsafe_allow_html=True,
        )
        safe_page_link("pages/medicine_information.py", label="Explore Medicines", icon="➡️", width="stretch")
    with qa8:
        st.markdown(
            f"<div class='hc-card hc-card-hover'><strong>📈 ML Comparison</strong><br>"
            f"<span style='font-size:0.84rem;color:{colors['text_secondary']};'>Compare model ROC-AUC, PR curves &amp; benchmarks.</span></div>",
            unsafe_allow_html=True,
        )
        safe_page_link("pages/ml_comparison.py", label="Compare Models", icon="➡️", width="stretch")

    st.markdown("---")

    # Analytics & Recent Activity Row
    col_chart, col_recent = st.columns([1.45, 1])
    with col_chart:
        st.markdown("### Verified Model Evaluation Metrics")
        st.caption("Live test-set metrics reported by the backend model registry (`/api/prediction/models`).")
        with st.container():
            plot_model_metrics_chart(models_data)

    with col_recent:
        st.markdown("### Recent Prediction Activity")
        if not user_id:
            st.info("Sign in from the sidebar to view your personal prediction history and activity timeline.")
            safe_page_link("pages/login.py", label="Go to Login", icon="🔑")
        elif predictions:
            for item in predictions[:4]:
                conf = float(item.get("confidence", 0.0))
                st.markdown(
                    f"""
                    <div class="hc-card" style="padding:0.85rem 1rem; margin-bottom:0.65rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <strong style="color:{colors['text_primary']};">{item.get('predicted_disease', 'N/A')}</strong>
                            <span class="hc-badge hc-badge-blue">{conf:.1f}%</span>
                        </div>
                        <div style="font-size:0.78rem; color:{colors['text_secondary']}; margin-top:0.25rem;">
                            {item.get('created_at', 'Unknown date')} &bull; {item.get('model_version', 'ML Pipeline')}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            safe_page_link("pages/dashboard.py", label="View Full Patient Dashboard", icon="📊")
        else:
            st.info("No screenings recorded yet. Run a prediction from the Disease Prediction page.")

    if user_id and (predictions or health_records):
        tr1, tr2 = st.columns(2)
        with tr1:
            st.markdown("### Your Screening Probability Trend")
            if predictions:
                plot_prediction_timeline_chart(predictions)
            else:
                render_empty_state("No Screenings Yet", "Run any ML disease prediction module to track screening probabilities.", icon="🩺")
        with tr2:
            st.markdown("### Health Intake Trend")
            if len(health_records) >= 2:
                plot_health_records_trend_chart(health_records)
            else:
                render_empty_state("Need More Health Records", "Submit at least 2 health intake logs to visualize your symptom trend.", icon="📋")

    if user_id and user_role == "patient":
        st.markdown("### My Doctors & Consultations")
        dc1, dc2 = st.columns(2)
        with dc1:
            if active_doctors:
                for doc in active_doctors[:3]:
                    st.markdown(
                        f"<div class='hc-card' style='padding:0.8rem 1rem; margin-bottom:0.55rem;'>"
                        f"<strong>Dr. {doc.get('doctor_name', 'Doctor')}</strong> &bull; "
                        f"<span class='hc-badge hc-badge-green'>Consent Approved</span><br>"
                        f"<span style='font-size:0.82rem; color:{colors['text_secondary']};'>{doc.get('specialization', 'General')}</span></div>",
                        unsafe_allow_html=True,
                    )
            else:
                render_empty_state("No Active Doctor Connections", "Approve a doctor assignment request to share records securely.", icon="🤝")
            safe_page_link("pages/patient_doctor_requests.py", label="Manage Doctor Requests", icon="🤝")
        with dc2:
            if consultations:
                for note in consultations[:3]:
                    st.markdown(
                        f"<div class='hc-card' style='padding:0.8rem 1rem; margin-bottom:0.55rem;'>"
                        f"<strong>{note.get('diagnosis_summary', 'Consultation Note')}</strong><br>"
                        f"<span style='font-size:0.82rem; color:{colors['text_secondary']};'>"
                        f"Dr. {note.get('doctor_name', 'Doctor')} &bull; {note.get('created_at', '')}</span></div>",
                        unsafe_allow_html=True,
                    )
            else:
                render_empty_state("No Consultations Yet", "Doctor-authored consultation notes will appear here after an approved visit.", icon="📝")
            safe_page_link("pages/ai_chatbot.py", label="Ask AI Healthcare Chatbot", icon="🤖")

    st.markdown("---")

    # Available Disease Prediction Modules
    st.markdown("### Disease Prediction Modules")
    module_specs = [
        ("heart_disease", "Heart Disease (Combined)", "Multi-cohort cardiovascular screening (918 unique records).", "❤️", False),
        ("heart_disease_cleveland", "Heart Disease (Cleveland)", "Cleveland clinical cohort cardiovascular screening (303 records).", "🫀", False),
        ("diabetes_pima", "Diabetes (PIMA)", "Leakage-free Logistic Regression pipeline on 8 clinical features.", "🩸", False),
        ("liver_disease", "Liver Disease (ILPD)", "Balanced Random Forest liver biochemistry screening (570 records).", "🧪", False),
        ("kidney_disease", "Kidney Disease (CKD)", "Calibrated SVM screening across 13 renal & blood parameters.", "🫘", False),
        ("nhanes_cardiometabolic", "NHANES Cardiometabolic", "Adult cardiometabolic diabetes screening (5,581 NHANES records).", "📊", False),
        ("obesity_classification", "Obesity Classification", "Awaiting companion CSV dataset (`ObesityDataSet_raw_and_data_sinthetic.csv`).", "⚖️", True),
        ("blood_cell_cancer", "Blood Cell Cancer Detection", "Awaiting companion image dataset (`bloodcells_dataset/`).", "🔬", True),
    ]

    for idx in range(0, len(module_specs), 2):
        c_left, c_right = st.columns(2)
        for col, spec in zip((c_left, c_right), module_specs[idx : idx + 2]):
            m_key, m_title, m_desc, m_icon, is_pend = spec
            with col:
                render_model_overview_card(
                    title=m_title,
                    description=m_desc,
                    icon=m_icon,
                    model_meta=models_data.get(m_key, {}),
                    is_pending=is_pend,
                )

    st.markdown("---")

    # Health & Wellness Tips from actual MySQL backend
    st.markdown("### Health & Wellness Highlights")
    ok_w, wellness_items, _ = api_get("/api/wellness/search", timeout=5)
    if ok_w and isinstance(wellness_items, list) and wellness_items:
        w_cols = st.columns(min(3, len(wellness_items)))
        for col, item in zip(w_cols, wellness_items[:3]):
            with col:
                st.markdown(
                    f"""
                    <div class="hc-card" style="height:100%;">
                        <span class="hc-badge hc-badge-blue">{item.get('category', 'Wellness')}</span>
                        <h4 style="margin:0.55rem 0 0.35rem 0; font-size:1rem;">{item.get('title', 'Wellness Tip')}</h4>
                        <p style="font-size:0.85rem; color:{colors['text_secondary']}; margin:0;">
                            {item.get('description', '')}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        st.info("Visit the Wellness Guidance and Precautions pages to browse preventive health tips.")

    st.warning(
        "**Medical Disclaimer:** This system is an academic decision-support platform. "
        "All predictions are statistical estimates, not confirmed medical diagnoses. "
        "Always consult qualified healthcare professionals for clinical decisions."
    )


if __name__ == "__main__":
    st.set_page_config(
        page_title="MediAssist AI | Healthcare Dashboard",
        page_icon="🩺",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    render_home_dashboard()
