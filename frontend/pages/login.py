"""
User Login Module — Modern Healthcare Portal Authentication
Preserves FastAPI /api/users/login integration and st.session_state keys.
"""

import streamlit as st
from frontend.components import (
    inject_global_css,
    render_sidebar,
    safe_page_link,
    render_page_header,
    api_post,
    COLORS,
)
from frontend.components.api_client import normalize_email, is_valid_email

st.set_page_config(
    page_title="Login | MediAssist AI",
    page_icon="🔑",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="login")

if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "user_name" not in st.session_state:
    st.session_state.user_name = None
if "user_role" not in st.session_state:
    st.session_state.user_role = None
if "auth_token" not in st.session_state:
    st.session_state.auth_token = None

render_page_header(
    title="Patient Sign In",
    subtitle="Access your personal health records, AI screening modules, and prediction history.",
    badge_text="Secure Portal",
    badge_tone="blue",
)

col_spacer_l, col_main, col_spacer_r = st.columns([1, 1.4, 1])

with col_main:
    if st.session_state.user_id:
        st.markdown(
            f"""
            <div class="hc-card" style="border-left: 5px solid {COLORS['success']};">
                <h3 style="margin-top:0;">Signed In</h3>
                <p style="color:{COLORS['text_secondary']}; margin-bottom:0.5rem;">
                    Currently logged in as <strong>{st.session_state.user_name}</strong>
                    (User ID: <code>{st.session_state.user_id}</code>).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        with c1:
            safe_page_link("pages/dashboard.py", label="Go to Patient Dashboard", icon="📊", width="stretch")
        with c2:
            if st.button("🚪 Logout", type="primary", width="stretch"):
                api_post("/api/users/logout", {})
                st.session_state.user_id = None
                st.session_state.user_name = None
                st.session_state.user_role = None
                st.session_state.auth_token = None
                st.success("You have been logged out.")
                st.rerun()
    else:
        with st.form("login_form"):
            st.markdown("### Account Credentials")
            email = st.text_input("Email Address", placeholder="patient@example.com")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Sign In", type="primary", width="stretch")

        if submitted:
            clean_email = normalize_email(email)
            errors = []
            if not clean_email:
                errors.append("Email address is required.")
            elif not is_valid_email(clean_email):
                errors.append("Please enter a valid email address (e.g., name@example.com).")
            if not password:
                errors.append("Password is required.")

            if errors:
                for err in errors:
                    st.error(err)
            else:
                with st.spinner("Authenticating..."):
                    ok, status_code, data, err_msg = api_post(
                        "/api/users/login",
                        {"email": clean_email, "password": password},
                    )
                if ok and isinstance(data, dict):
                    st.session_state.user_id = data.get("user_id")
                    st.session_state.user_name = data.get("name")
                    st.session_state.user_role = data.get("role", "patient")
                    st.session_state.auth_token = data.get("access_token")
                    st.success(f"Welcome back, {st.session_state.user_name} ({st.session_state.user_role.title()})!")
                    st.rerun()
                elif status_code == 404:
                    st.error("Account not found for this email address. Please check your email or register.")
                elif status_code == 401:
                    st.error("Incorrect password. Please try again.")
                elif status_code == 422:
                    st.error(f"Validation error: {err_msg}")
                else:
                    st.error(err_msg or "Login failed. Please try again.")

        st.markdown("---")
        st.info("New to MediAssist AI? Create a patient account on the Register page.")
        safe_page_link("pages/register.py", label="Create an Account", icon="📝")
