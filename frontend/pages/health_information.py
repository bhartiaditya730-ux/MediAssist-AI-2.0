"""
Health Information Module
Structured patient health intake form backed by MySQL (/api/health/save).
"""

import streamlit as st
from frontend.components import (
    inject_global_css,
    render_sidebar,
    safe_page_link,
    render_page_header,
    api_post,
)

st.set_page_config(
    page_title="Health Information | MediAssist AI",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="health_info")

render_page_header(
    title="Health Information Intake",
    subtitle="Record your personal health profile, active symptoms, medical history, and lifestyle factors.",
    badge_text="Patient Intake",
    badge_tone="blue",
)

if not st.session_state.get("user_id"):
    st.error("Please sign in first to submit and store health information.")
    safe_page_link("pages/login.py", label="Sign In", icon="🔑")
    st.stop()

COMMON_SYMPTOMS = [
    "Fever", "Cough", "Headache", "Fatigue", "Shortness of breath",
    "Chest pain", "Abdominal pain", "Nausea", "Vomiting", "Diarrhea",
    "Dizziness", "Joint pain", "Muscle pain", "Sore throat", "Runny nose",
    "Loss of taste/smell", "Skin rash", "Swelling", "Palpitations", "Other",
]

with st.form("health_info_form"):
    st.markdown("#### 1. Personal Information")
    c1, c2 = st.columns(2)
    with c1:
        age = st.number_input("Age (years)", min_value=1, max_value=120, value=25)
    with c2:
        gender = st.selectbox("Gender", ["Male", "Female", "Other", "Prefer not to say"])

    st.markdown("#### 2. Symptoms & Duration")
    selected_symptoms = st.multiselect(
        "Select active symptoms",
        options=COMMON_SYMPTOMS,
        placeholder="Choose symptoms you are experiencing",
    )
    custom_symptoms = st.text_input(
        "Other symptoms (comma separated)",
        placeholder="e.g., back pain, blurred vision",
    )
    c1, c2 = st.columns(2)
    with c1:
        duration = st.selectbox(
            "Symptom duration",
            ["Less than 24 hours", "1-3 days", "4-7 days", "1-2 weeks", "More than 2 weeks"],
        )
    with c2:
        severity = st.select_slider(
            "Overall symptom severity",
            options=["Mild", "Moderate", "Severe", "Very Severe"],
        )

    st.markdown("#### 3. Medical History & Medications")
    c1, c2 = st.columns(2)
    with c1:
        medical_history = st.text_area(
            "Relevant medical history",
            placeholder="e.g., diabetes, hypertension, previous surgeries, known allergies...",
            height=100,
        )
    with c2:
        current_medications = st.text_area(
            "Current medications (if any)",
            placeholder="List any medications you are currently taking...",
            height=100,
        )

    st.markdown("#### 4. Lifestyle Factors")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        smoking = st.selectbox("Smoking status", ["Never", "Former smoker", "Current smoker"])
    with c2:
        alcohol = st.selectbox("Alcohol consumption", ["None", "Occasional", "Regular", "Heavy"])
    with c3:
        exercise = st.selectbox("Exercise frequency", ["Never", "Rarely", "Weekly", "Daily"])
    with c4:
        diet = st.selectbox("Diet type", ["Regular", "Vegetarian", "Vegan", "Keto", "Other"])

    submitted = st.form_submit_button("Save Health Information", type="primary", width="stretch")

if submitted:
    all_symptoms = selected_symptoms.copy()
    if custom_symptoms:
        all_symptoms.extend([s.strip() for s in custom_symptoms.split(",") if s.strip()])

    payload = {
        "user_id": st.session_state.user_id,
        "age": age,
        "gender": gender,
        "symptoms": all_symptoms,
        "duration": duration,
        "severity": severity,
        "medical_history": medical_history,
        "current_medications": current_medications,
        "smoking": smoking,
        "alcohol": alcohol,
        "exercise": exercise,
        "diet": diet,
    }

    with st.spinner("Saving health record..."):
        ok, _, _, err_msg = api_post("/api/health/save", payload, timeout=10)

    if ok:
        st.success("Health information saved successfully to your patient record!")
    else:
        st.error(err_msg or "Failed to save health information.")

st.info("Your saved health records can be reviewed anytime on the Patient Dashboard.")
