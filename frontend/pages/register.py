"""
User Registration Module — Modern Healthcare Portal Onboarding
Preserves FastAPI /api/users/register integration.
"""

import streamlit as st
from frontend.components import (
    inject_global_css,
    render_sidebar,
    safe_page_link,
    render_page_header,
    api_post,
)
from frontend.components.api_client import normalize_email, is_valid_email

st.set_page_config(
    page_title="Register | MediAssist AI",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="register")

render_page_header(
    title="Create Patient Account",
    subtitle="Register to store health records securely and run AI disease risk screenings.",
    badge_text="New Patient",
    badge_tone="blue",
)

col_spacer_l, col_main, col_spacer_r = st.columns([1, 1.4, 1])

with col_main:
    with st.form("register_form"):
        st.markdown("### Patient Registration")
        name = st.text_input("Full Name", placeholder="Enter your full name")
        email = st.text_input("Email Address", placeholder="patient@example.com")
        c1, c2 = st.columns(2)
        with c1:
            password = st.text_input("Password", type="password", placeholder="Minimum 6 characters")
        with c2:
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")

        submitted = st.form_submit_button("Create Account", type="primary", width="stretch")

    if submitted:
        clean_name = (name or "").strip()
        clean_email = normalize_email(email)
        errors = []
        if not clean_name:
            errors.append("Full name is required.")
        if not clean_email:
            errors.append("Email address is required.")
        elif not is_valid_email(clean_email):
            errors.append("Please enter a valid email address (e.g., name@example.com).")
        if not password:
            errors.append("Password is required.")
        elif len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        if errors:
            for err in errors:
                st.error(err)
        else:
            with st.spinner("Creating your account..."):
                ok, status_code, data, err_msg = api_post(
                    "/api/users/register",
                    {"name": clean_name, "email": clean_email, "password": password},
                )
            if ok:
                st.success("Registration successful! You can now sign in.")
                safe_page_link("pages/login.py", label="Proceed to Login", icon="🔑")
            elif status_code == 400:
                st.error(err_msg or "An account with this email already exists.")
            elif status_code == 422:
                st.error(f"Validation error: {err_msg}")
            else:
                st.error(err_msg or "Registration failed. Please try again.")

    st.markdown("---")
    st.info("Already registered? Sign in with your credentials.")
    safe_page_link("pages/login.py", label="Go to Login", icon="🔑")
