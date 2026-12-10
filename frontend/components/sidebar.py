"""
Reusable Sidebar Navigation Component for the Healthcare SaaS Dashboard.
"""

import streamlit as st
from streamlit.errors import StreamlitPageNotFoundError
from frontend.components.style import get_theme_colors, get_theme_mode


def safe_page_link(page: str, label: str, icon: str = "", width: str = "content") -> None:
    """Render st.page_link in multipage mode and fall back gracefully in isolated page tests."""
    try:
        st.page_link(page, label=label, icon=icon or None, width=width)
    except StreamlitPageNotFoundError:
        st.caption(f"{icon} {label}".strip())


PATIENT_NAV_ITEMS = [
    {"key": "home", "page": "app.py", "label": "Home Dashboard", "icon": "🏠"},
    {"key": "dashboard", "page": "pages/dashboard.py", "label": "Patient Profile", "icon": "👤"},
    {"key": "health_info", "page": "pages/health_information.py", "label": "Health Information", "icon": "📋"},
    {"key": "prediction", "page": "pages/disease_prediction.py", "label": "Disease Prediction", "icon": "🩺"},
    {"key": "chatbot", "page": "pages/ai_chatbot.py", "label": "AI Healthcare Chatbot", "icon": "🤖"},
    {"key": "medical_nlp", "page": "pages/medical_nlp.py", "label": "Medical NLP Analyzer", "icon": "🧠"},
    {"key": "transformer_nlp", "page": "pages/transformer_healthcare_nlp.py", "label": "Transformer NLP (PubMedBERT)", "icon": "🔬"},
    {"key": "ml_comparison", "page": "pages/ml_comparison.py", "label": "ML Model Comparison", "icon": "📈"},
    {"key": "adv_blood_cell", "page": "pages/advanced_blood_cell_classification.py", "label": "Blood Cell CNN & Grad-CAM", "icon": "🔬"},
    {"key": "doctor_requests", "page": "pages/patient_doctor_requests.py", "label": "My Doctor Requests", "icon": "🤝"},
    {"key": "medicine", "page": "pages/medicine_information.py", "label": "Medicine Information", "icon": "💊"},
    {"key": "precautions", "page": "pages/precautions.py", "label": "Precautions", "icon": "🛡️"},
    {"key": "wellness", "page": "pages/wellness.py", "label": "Wellness Guidance", "icon": "🌿"},
    {"key": "hospitals", "page": "pages/hospitals.py", "label": "Smart Hospital Finder", "icon": "🏥"},
]

DOCTOR_NAV_ITEMS = [
    {"key": "doctor_portal", "page": "pages/doctor_portal.py", "label": "Doctor Portal", "icon": "👨‍⚕️"},
    {"key": "medical_nlp", "page": "pages/medical_nlp.py", "label": "Medical NLP Analyzer", "icon": "🧠"},
    {"key": "transformer_nlp", "page": "pages/transformer_healthcare_nlp.py", "label": "Transformer NLP (PubMedBERT)", "icon": "🔬"},
    {"key": "hospitals", "page": "pages/hospitals.py", "label": "Smart Hospital Finder", "icon": "🏥"},
    {"key": "chatbot", "page": "pages/ai_chatbot.py", "label": "AI Healthcare Chatbot", "icon": "🤖"},
]

ADMIN_NAV_ITEMS = [
    {"key": "admin_portal", "page": "pages/admin_portal.py", "label": "Admin Portal", "icon": "🛡️"},
    {"key": "medical_nlp", "page": "pages/medical_nlp.py", "label": "Medical NLP Analyzer", "icon": "🧠"},
    {"key": "transformer_nlp", "page": "pages/transformer_healthcare_nlp.py", "label": "Transformer NLP (PubMedBERT)", "icon": "🔬"},
    {"key": "ml_comparison", "page": "pages/ml_comparison.py", "label": "ML Model Comparison", "icon": "📈"},
    {"key": "adv_blood_cell", "page": "pages/advanced_blood_cell_classification.py", "label": "Blood Cell CNN & Grad-CAM", "icon": "🔬"},
    {"key": "hospitals", "page": "pages/hospitals.py", "label": "Smart Hospital Finder", "icon": "🏥"},
    {"key": "chatbot", "page": "pages/ai_chatbot.py", "label": "AI Healthcare Chatbot", "icon": "🤖"},
]


def render_sidebar(active_page: str = "home") -> None:
    """
    Render branded sidebar navigation with active page highlighting,
    light/dark theme switcher, and session-compatible login/logout controls.
    """
    colors = get_theme_colors()
    theme_mode = get_theme_mode()
    with st.sidebar:
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(135deg, {colors['primary']} 0%, {colors['secondary']} 100%);
                border-radius: 14px;
                padding: 1rem 1rem;
                color: #FFFFFF;
                margin-bottom: 0.75rem;
                box-shadow: 0 4px 14px rgba(37, 99, 235, 0.22);
            ">
                <div style="display:flex; align-items:center; gap:0.65rem;">
                    <div style="
                        width:38px; height:38px; border-radius:10px;
                        background:rgba(255,255,255,0.2);
                        display:flex; align-items:center; justify-content:center;
                        font-size:1.3rem;
                    ">🩺</div>
                    <div>
                        <div style="font-weight:700; font-size:1.05rem; line-height:1.15; color:#FFFFFF;">
                            MediAssist AI
                        </div>
                        <div style="font-size:0.74rem; opacity:0.92; color:#FFFFFF;">
                            Healthcare Decision Support
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Light / Dark Theme Toggle
        toggle_label = "🌙 Switch to Dark Mode" if theme_mode == "light" else "☀️ Switch to Light Mode"
        if st.button(toggle_label, key="sidebar_theme_toggle", width="stretch"):
            st.session_state["ui_theme"] = "dark" if theme_mode == "light" else "light"
            st.rerun()

        # User session status chip
        user_id = st.session_state.get("user_id")
        user_name = st.session_state.get("user_name")
        user_role = (st.session_state.get("user_role") or "patient").lower()
        role_display = {"admin": "Administrator", "doctor": "Doctor", "patient": "Patient"}.get(user_role, "Patient")
        if user_id:
            st.markdown(
                f"""
                <div style="
                    background-color:{colors['light_blue']};
                    border:1px solid {colors['border']};
                    border-radius:10px;
                    padding:0.6rem 0.8rem;
                    margin-bottom:0.85rem;
                ">
                    <div style="font-size:0.72rem; font-weight:600; color:{colors['dark_blue']}; text-transform:uppercase;">
                        Signed In {role_display}
                    </div>
                    <div style="font-size:0.9rem; font-weight:600; color:{colors['text_primary']};">
                        {user_name or role_display} <span style="color:{colors['text_secondary']}; font-weight:400;">(#{user_id})</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div style="
                    background-color:{colors['surface_alt']};
                    border:1px solid {colors['border']};
                    border-radius:10px;
                    padding:0.6rem 0.8rem;
                    margin-bottom:0.85rem;
                ">
                    <div style="font-size:0.78rem; font-weight:600; color:{colors['text_secondary']};">
                        Guest Mode — Sign in to save & view personal records
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"<div style='font-size:0.72rem; font-weight:700; color:{colors['text_secondary']}; "
            "text-transform:uppercase; letter-spacing:0.06em; margin:0.25rem 0 0.45rem 0.25rem;'>"
            "Navigation</div>",
            unsafe_allow_html=True,
        )

        user_role = st.session_state.get("user_role") or "patient"
        if user_role == "admin" and user_id:
            nav_items = ADMIN_NAV_ITEMS
        elif user_role == "doctor" and user_id:
            nav_items = DOCTOR_NAV_ITEMS
        else:
            nav_items = PATIENT_NAV_ITEMS

        for item in nav_items:
            if item["key"] == active_page:
                st.markdown(
                    f"<div class='hc-nav-active'>{item['icon']} &nbsp;{item['label']}</div>",
                    unsafe_allow_html=True,
                )
            else:
                safe_page_link(item["page"], label=item["label"], icon=item["icon"])

        st.markdown("---")
        st.markdown(
            f"<div style='font-size:0.72rem; font-weight:700; color:{colors['text_secondary']}; "
            "text-transform:uppercase; letter-spacing:0.06em; margin:0 0 0.45rem 0.25rem;'>"
            "Account</div>",
            unsafe_allow_html=True,
        )

        if user_id:
            if st.button("🚪 Logout", width="stretch", key="sidebar_logout_btn"):
                from frontend.components.api_client import api_post
                api_post("/api/users/logout", {})
                st.session_state.user_id = None
                st.session_state.user_name = None
                st.session_state.user_role = None
                st.session_state.auth_token = None
                st.success("Logged out successfully.")
                st.rerun()
        else:
            if active_page == "login":
                st.markdown("<div class='hc-nav-active'>🔑 &nbsp;Login</div>", unsafe_allow_html=True)
            else:
                safe_page_link("pages/login.py", label="Login", icon="🔑")
            if active_page == "register":
                st.markdown("<div class='hc-nav-active'>📝 &nbsp;Register (Patient)</div>", unsafe_allow_html=True)
            else:
                safe_page_link("pages/register.py", label="Register (Patient)", icon="📝")
            if active_page == "doctor_portal":
                st.markdown("<div class='hc-nav-active'>👨‍⚕️ &nbsp;Doctor Registration</div>", unsafe_allow_html=True)
            else:
                safe_page_link("pages/doctor_portal.py", label="Doctor Registration", icon="👨‍⚕️")

        st.markdown("---")
        st.caption(
            "**Medical Disclaimer:** Academic decision-support tool only. "
            "Outputs are not confirmed diagnoses. Always consult a qualified doctor."
        )
