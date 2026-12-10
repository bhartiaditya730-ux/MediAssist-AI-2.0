"""
Patient Consent & Doctor Consultations Page
Allows authenticated patients to review doctor assignment requests, approve/reject,
revoke active consent, and view doctor-authored consultation notes.
"""

import streamlit as st
from frontend.components import (
    COLORS,
    api_get,
    api_post,
    inject_global_css,
    render_page_header,
    render_sidebar,
    safe_page_link,
)

st.set_page_config(
    page_title="My Doctor Requests | MediAssist AI",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="doctor_requests")

render_page_header(
    title="My Doctor Requests & Consultations",
    subtitle="Manage doctor access consent for your health records and view doctor-authored consultation notes.",
    badge_text="Patient Consent Control",
    badge_tone="blue",
)

if not st.session_state.get("user_id") or not st.session_state.get("auth_token"):
    st.error("Please sign in as a patient to manage doctor consent requests.")
    safe_page_link("pages/login.py", label="Sign In", icon="🔑")
    st.stop()

if st.session_state.get("user_role", "patient") != "patient":
    st.warning("This page is for patient accounts.")
    st.stop()

tab_req, tab_dir, tab_cons = st.tabs(["🤝 Doctor Assignment Requests", "👨‍⚕️ Approved Doctors Directory", "📝 My Consultations"])

with tab_req:
    ok_r, reqs, err_r = api_get("/api/patient/doctor-requests", timeout=10)
    if not ok_r:
        st.error(err_r or "Failed to load doctor requests.")
    elif not reqs:
        st.info("You have no doctor assignment requests at this time.")
    else:
        for r in reqs:
            aid = r["assignment_id"]
            a_stat = r["assignment_status"]
            c_stat = r["consent_status"]
            badge_cls = "hc-badge-green" if c_stat == "approved" else ("hc-badge-amber" if c_stat == "pending" else "hc-badge-red")
            st.markdown(
                f"""
                <div class="hc-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                        <strong>👨‍⚕️ Dr. {r.get('doctor_name')} ({r.get('specialization')})</strong>
                        <span class="hc-badge {badge_cls}">Status: {a_stat.upper()} / Consent: {c_stat.upper()}</span>
                    </div>
                    <p style="font-size:0.86rem; color:{COLORS['text_secondary']}; margin:0.45rem 0 0 0;">
                        Qualification: {r.get('qualification')} | Authority: {r.get('registration_authority')} |
                        Experience: {r.get('experience_years')} yrs | Clinic: {r.get('clinic_address')}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            c1, c2, c3 = st.columns(3)
            if c_stat == "pending":
                with c1:
                    if st.button("✅ Approve Consent", key=f"app_req_{aid}", type="primary", width="stretch"):
                        ok_a, _, _, err_a = api_post(f"/api/patient/doctor-requests/{aid}/approve", {})
                        if ok_a:
                            st.success("Consent approved.")
                            st.rerun()
                        else:
                            st.error(err_a)
                with c2:
                    if st.button("❌ Reject Request", key=f"rej_req_{aid}", width="stretch"):
                        ok_j, _, _, err_j = api_post(f"/api/patient/doctor-requests/{aid}/reject", {})
                        if ok_j:
                            st.info("Request rejected.")
                            st.rerun()
                        else:
                            st.error(err_j)
            elif c_stat == "approved":
                with c3:
                    if st.button("🚫 Revoke Consent", key=f"rev_req_{aid}", width="stretch"):
                        ok_v, _, _, err_v = api_post(f"/api/patient/consent/{aid}/revoke", {})
                        if ok_v:
                            st.warning("Consent revoked immediately.")
                            st.rerun()
                        else:
                            st.error(err_v)

with tab_dir:
    ok_d, approved_docs, err_d = api_get("/api/patient/doctors", timeout=10)
    if not ok_d:
        st.error(err_d or "Failed to load approved doctors directory.")
    elif not approved_docs:
        st.info("No approved doctors are currently listed.")
    else:
        for doc in approved_docs:
            st.markdown(
                f"""
                <div class="hc-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                        <strong>👨‍⚕️ {doc.get('doctor_name')} ({doc.get('specialization')})</strong>
                        <span class="hc-badge hc-badge-green">VERIFIED</span>
                    </div>
                    <p style="font-size:0.86rem; color:{COLORS['text_secondary']}; margin:0.45rem 0 0 0;">
                        Qualification: {doc.get('qualification')} | Authority: {doc.get('registration_authority')} |
                        Experience: {doc.get('experience_years')} yrs | Clinic: {doc.get('clinic_address')}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

with tab_cons:
    ok_c, notes, err_c = api_get("/api/patient/consultations", timeout=10)
    if not ok_c:
        st.error(err_c or "Failed to load consultation notes.")
    elif not notes:
        st.info("No doctor-authored consultation notes recorded yet.")
    else:
        for n in notes:
            with st.expander(f"🩺 Dr. {n.get('doctor_name')} ({n.get('specialization')}) — {n.get('consultation_date')}"):
                st.caption("Author: Licensed Clinician Note (Doctor-Authored, Not AI-Generated)")
                st.markdown(f"**Symptoms Recorded:** {n.get('symptoms_recorded') or 'None'}")
                st.markdown(f"**Clinical Observations:** {n.get('clinical_observations')}")
                st.markdown(f"**Doctor Notes:** {n.get('doctor_notes')}")
                st.markdown(f"**Follow-Up Recommendation:** {n.get('follow_up_recommendation') or 'None'}")
