"""
Medical NLP – Symptom Analyzer Page
Extracts structured symptoms, negation/uncertainty, duration, severity, frequency,
and body locations from user-written health descriptions without diagnosing.
"""

import pandas as pd
import streamlit as st
from frontend.components import (
    COLORS,
    api_post,
    inject_global_css,
    render_empty_state,
    render_page_header,
    render_sidebar,
    safe_page_link,
)

st.set_page_config(
    page_title="Medical NLP – Symptom Analyzer | MediAssist AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="medical_nlp")

render_page_header(
    title="Medical NLP – Symptom Analyzer",
    subtitle="Extract structured symptoms, negation scope, uncertainty, duration, severity, frequency, and body locations from free-text descriptions.",
    badge_text="Offline Rule-Based NLP",
    badge_tone="blue",
)

st.info(
    "This tool extracts information from health-related text for educational and organizational purposes. "
    "It does not diagnose diseases or replace professional medical advice."
)

if not st.session_state.get("user_id"):
    st.error("Please sign in first to use the Medical NLP Symptom Analyzer.")
    safe_page_link("pages/login.py", label="Sign In to Continue", icon="🔑")
    st.stop()

user_id = st.session_state.user_id

if "nlp_input_text" not in st.session_state:
    st.session_state.nlp_input_text = ""
if "nlp_result" not in st.session_state:
    st.session_state.nlp_result = None

st.markdown("#### Enter Health Description")
c_s1, c_s2, c_s3 = st.columns(3)
with c_s1:
    if st.button("Sample 1: Headache + Fever, No Cough", key="nlp_sample_1", width="stretch"):
        st.session_state.nlp_input_text = "I have a headache and mild fever since yesterday, but no cough."
with c_s2:
    if st.button("Sample 2: Uncertain & Resolved", key="nlp_sample_2", width="stretch"):
        st.session_state.nlp_input_text = "I might have chest pain occasionally, and my fever has stopped."
with c_s3:
    if st.button("Sample 3: Family History Scope", key="nlp_sample_3", width="stretch"):
        st.session_state.nlp_input_text = "My mother has diabetes, but I do not. I have severe fatigue for three days."

user_text = st.text_area(
    "Describe your symptoms, duration, severity, or frequency",
    key="nlp_input_text",
    height=130,
    placeholder="Example: I have been experiencing a headache and mild fever for three days, but I do not have a cough.",
)

c_btn1, c_btn2 = st.columns([2, 1])
with c_btn1:
    analyze_clicked = st.button("🔍 Analyze Symptoms", type="primary", key="btn_nlp_analyze", width="stretch")
with c_btn2:
    clear_clicked = st.button("🧹 Clear / Reset", key="btn_nlp_clear", width="stretch")

if clear_clicked:
    st.session_state.nlp_input_text = ""
    st.session_state.nlp_result = None
    st.rerun()

if analyze_clicked:
    if not user_text or not user_text.strip():
        st.warning("Please enter a health description before analyzing.")
    else:
        with st.spinner("Running offline Medical NLP extraction pipeline..."):
            ok, _, data, err = api_post(
                "/api/medical-nlp/extract",
                {"text": user_text, "user_id": user_id},
                timeout=15,
            )
        if ok and isinstance(data, dict):
            st.session_state.nlp_result = data
        else:
            st.error(err or "Failed to analyze health description.")

res = st.session_state.get("nlp_result")
if isinstance(res, dict):
    for w in res.get("warnings", []):
        st.error(w)

    st.markdown("---")
    st.markdown("### Extracted Clinical Entities")

    symptoms = res.get("symptoms", [])
    STATUS_BADGE = {
        "present": "🟢 Present",
        "absent": "🔴 Absent",
        "uncertain": "🟡 Uncertain",
        "resolved": "⚪ Resolved",
        "historical": "📘 Historical",
        "family_history": "👪 Family History (Not User)",
    }

    if symptoms:
        rows = [
            {
                "Symptom": s["normalized_name"].title(),
                "Original Phrase": s["original_phrase"],
                "Status": STATUS_BADGE.get(s["status"], s["status"].title()),
                "Severity": (s["severity"].title() if s.get("severity") else "Not specified"),
                "Subject": s.get("subject", "patient").replace("_", " ").title(),
                "Method": s.get("extraction_method", "documented_vocabulary"),
            }
            for s in symptoms
        ]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    else:
        render_empty_state(
            "No Documented Symptoms Detected",
            "No terms from the documented symptom vocabulary were matched in your description.",
            icon="🔎",
        )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        dur_list = [d["original_phrase"] for d in res.get("duration", [])]
        st.markdown(
            f"<div class='hc-card'><strong>⏱️ Duration</strong><br><span style='color:{COLORS['text_secondary']};'>{', '.join(dur_list) if dur_list else 'Not specified'}</span></div>",
            unsafe_allow_html=True,
        )
    with m2:
        sev_list = [s["original_phrase"] for s in res.get("severity", [])]
        st.markdown(
            f"<div class='hc-card'><strong>📊 Severity</strong><br><span style='color:{COLORS['text_secondary']};'>{', '.join(sev_list) if sev_list else 'Not specified'}</span></div>",
            unsafe_allow_html=True,
        )
    with m3:
        freq_list = [f["original_phrase"] for f in res.get("frequency", [])]
        st.markdown(
            f"<div class='hc-card'><strong>🔁 Frequency</strong><br><span style='color:{COLORS['text_secondary']};'>{', '.join(freq_list) if freq_list else 'Not specified'}</span></div>",
            unsafe_allow_html=True,
        )
    with m4:
        loc_list = res.get("body_locations", [])
        st.markdown(
            f"<div class='hc-card'><strong>📍 Body Locations</strong><br><span style='color:{COLORS['text_secondary']};'>{', '.join(loc_list) if loc_list else 'Not specified'}</span></div>",
            unsafe_allow_html=True,
        )

    meds = res.get("medication_mentions", [])
    if meds:
        st.info(f"**Medication Mentions (Informational Only):** {', '.join(meds)}")

    with st.expander("📄 View Structured Extraction JSON", expanded=False):
        st.json(res)
