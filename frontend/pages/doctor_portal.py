"""
Doctor Portal & Doctor Registration Page
Enforces doctor role and admin approval on backend endpoints.
"""

import streamlit as st
from frontend.components import (
    api_get,
    api_post,
    api_put,
    COLORS,
    inject_global_css,
    render_empty_state,
    render_metric_card,
    render_page_header,
    render_sidebar,
)
from frontend.components.api_client import is_valid_email, normalize_email
from frontend.components.doctor_components import (
    render_doctor_profile_card,
    render_doctor_status_banner,
)

st.set_page_config(
    page_title="Doctor Portal | MediAssist AI",
    page_icon="👨‍⚕️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="doctor_portal")

render_page_header(
    title="Doctor Portal & Clinical Workspace",
    subtitle="Manage your professional profile, consent-approved patients, and doctor-authored consultations.",
    badge_text="Doctor Workspace",
    badge_tone="blue",
)

# If logged out, show Doctor Registration form
if not st.session_state.get("user_id") or not st.session_state.get("auth_token"):
    st.info("Doctors: Register your professional account below (requires admin approval) or sign in via the Login page.")
    with st.form("doctor_register_form"):
        st.markdown("### Doctor Registration")
        c1, c2 = st.columns(2)
        with c1:
            d_name = st.text_input("Full Name", placeholder="Dr. Jane Doe")
            d_email = st.text_input("Email Address", placeholder="doctor@example.com")
            d_pass = st.text_input("Password", type="password", placeholder="Min 6 characters")
            d_qual = st.text_input("Qualification", placeholder="MBBS, MD")
            d_spec = st.text_input("Specialization", placeholder="Cardiology")
        with c2:
            d_regno = st.text_input("Medical Registration Number", placeholder="REG-2026-001")
            d_auth = st.text_input("Registration Authority", placeholder="State Medical Council")
            d_exp = st.number_input("Experience (years)", min_value=0, max_value=70, value=5)
            d_phone = st.text_input("Contact Number", placeholder="+1-555-0199")
            d_clinic = st.text_input("Clinic Address", placeholder="100 Medical Plaza, Suite 200")
        reg_sub = st.form_submit_button("Submit Doctor Registration", type="primary", width="stretch")

    if reg_sub:
        clean_email = normalize_email(d_email)
        if not d_name.strip() or not is_valid_email(clean_email) or len(d_pass) < 6:
            st.error("Please provide valid name, email, and password (min 6 chars).")
        else:
            ok_r, _, res_r, err_r = api_post(
                "/api/doctor/register",
                {
                    "name": d_name.strip(),
                    "email": clean_email,
                    "password": d_pass,
                    "qualification": d_qual.strip(),
                    "specialization": d_spec.strip(),
                    "registration_number": d_regno.strip(),
                    "registration_authority": d_auth.strip(),
                    "experience_years": int(d_exp),
                    "contact_number": d_phone.strip(),
                    "clinic_address": d_clinic.strip(),
                },
            )
            if ok_r:
                st.success(res_r.get("message", "Doctor registration submitted for admin approval."))
            else:
                st.error(err_r or "Doctor registration failed.")
    st.stop()

if st.session_state.get("user_role") != "doctor":
    st.error("Access denied: Doctor role required.")
    st.stop()

with st.spinner("Loading doctor workspace..."):
    ok_d, dash, err_d = api_get("/api/doctor/dashboard", timeout=10)
if not ok_d or not isinstance(dash, dict):
    st.error(err_d or "Failed to load doctor dashboard.")
    st.stop()

profile = dash["profile"]
render_doctor_status_banner(profile)

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_metric_card("Verification", profile.get("verification_status", "pending").upper(), profile.get("specialization", ""), "🪪")
with k2:
    render_metric_card("Consented Patients", str(dash["assigned_patients_count"]), "Active & approved consent", "🧑‍🤝‍🧑")
with k3:
    render_metric_card("Pending Requests", str(dash["pending_requests_count"]), "Awaiting patient consent", "⏳")
with k4:
    render_metric_card("Consultations", str(dash["consultations_count"]), "Doctor-authored notes", "📝")

st.markdown("")
tab_prof, tab_req, tab_pat, tab_cons = st.tabs([
    "🪪 My Profile",
    "📨 Assignment Requests",
    "🧑‍🤝‍🧑 Assigned Patients",
    "📝 Consultations",
])

with tab_prof:
    render_doctor_profile_card(profile)
    with st.form("doctor_profile_update_form"):
        st.markdown("#### Update Permitted Professional Details")
        c1, c2 = st.columns(2)
        with c1:
            u_qual = st.text_input("Qualification", value=profile.get("qualification", ""))
            u_spec = st.text_input("Specialization", value=profile.get("specialization", ""))
            u_exp = st.number_input("Experience (years)", 0, 70, int(profile.get("experience_years", 0)))
        with c2:
            u_phone = st.text_input("Contact Number", value=profile.get("contact_number", ""))
            u_clinic = st.text_area("Clinic Address", value=profile.get("clinic_address", ""), height=95)
        if st.form_submit_button("Save Profile Updates", type="primary", width="stretch"):
            ok_u, _, _, err_u = api_put(
                "/api/doctor/profile",
                {
                    "qualification": u_qual,
                    "specialization": u_spec,
                    "experience_years": int(u_exp),
                    "contact_number": u_phone,
                    "clinic_address": u_clinic,
                },
            )
            if ok_u:
                st.success("Profile updated.")
                st.rerun()
            else:
                st.error(err_u)

if profile.get("verification_status") != "approved":
    for t in (tab_req, tab_pat, tab_cons):
        with t:
            st.warning("This section is locked until an administrator approves your doctor account.")
    st.stop()

with tab_req:
    with st.form("request_patient_form"):
        st.markdown("#### Request Consent to Access a Patient")
        pat_email = st.text_input("Patient Registered Email", placeholder="patient@example.com")
        if st.form_submit_button("Send Assignment & Consent Request", type="primary", width="stretch"):
            ok_rq, _, _, err_rq = api_post("/api/doctor/assignments", {"patient_email": normalize_email(pat_email)})
            if ok_rq:
                st.success("Assignment request sent. Access remains locked until the patient approves consent.")
                st.rerun()
            else:
                st.error(err_rq)

    ok_al, assign_list, _ = api_get("/api/doctor/assignments", timeout=10)
    if ok_al and assign_list:
        st.markdown("#### Sent Assignment Requests")
        for a in assign_list:
            c_badge = "hc-badge-green" if a.get("consent_status") == "approved" else ("hc-badge-red" if a.get("consent_status") in ("rejected", "revoked") else "hc-badge-amber")
            st.markdown(
                f"<div class='hc-card' style='padding:0.85rem 1rem; margin-bottom:0.55rem;'>"
                f"<div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem;'>"
                f"<strong>{a['patient_name']}</strong> <span style='color:{COLORS['text_secondary']};'>({a['patient_email']})</span>"
                f"<span class='hc-badge {c_badge}'>Consent: {a['consent_status']}</span></div>"
                f"<div style='font-size:0.82rem; color:{COLORS['text_secondary']}; margin-top:0.25rem;'>Assignment Status: <code>{a['assignment_status']}</code></div>"
                f"</div>",
                unsafe_allow_html=True,
            )
    else:
        render_empty_state("No Assignment Requests Sent", "Use the form above to request consent from a registered patient.", icon="📨")

with tab_pat:
    ok_pl, patients, err_pl = api_get("/api/doctor/patients", timeout=10)
    if not ok_pl:
        st.error(err_pl)
    elif not patients:
        render_empty_state("No Consented Patients", "Patients must approve your assignment request before records become visible.", icon="🧑‍🤝‍🧑")
    else:
        sel_pat = st.selectbox(
            "Select Consented Patient",
            options=patients,
            format_func=lambda p: f"{p['patient_name']} ({p['patient_email']})",
        )
        with st.spinner("Loading consented patient records..."):
            ok_rec, rec_data, err_rec = api_get(f"/api/doctor/patients/{sel_pat['patient_id']}/records", timeout=10)
        if not ok_rec:
            st.error(err_rec)
        else:
            st.markdown("#### Patient Health Records")
            if rec_data["health_records"]:
                st.dataframe(rec_data["health_records"], width="stretch", hide_index=True)
            else:
                st.info("No health records saved by this patient.")
            st.markdown("#### Patient AI Screening History (Decision-Support Estimates Only)")
            if rec_data["prediction_history"]:
                st.dataframe(rec_data["prediction_history"], width="stretch", hide_index=True)
            else:
                st.info("No AI screening predictions recorded.")

with tab_cons:
    ok_pl2, patients2, _ = api_get("/api/doctor/patients", timeout=10)
    if ok_pl2 and patients2:
        with st.form("create_consultation_form"):
            st.markdown("#### Record New Consultation Note (Doctor-Authored)")
            c_pat = st.selectbox(
                "Patient",
                options=patients2,
                format_func=lambda p: f"{p['patient_name']} (#{p['patient_id']})",
                key="cons_pat_sel",
            )
            c_sym = st.text_input("Symptoms Recorded")
            c_obs = st.text_area("Clinical Observations")
            c_notes = st.text_area("Doctor Notes")
            c_fu = st.text_input("Follow-Up Recommendation")
            if st.form_submit_button("Save Consultation Note", type="primary", width="stretch"):
                ok_cn, _, _, err_cn = api_post(
                    "/api/doctor/consultations",
                    {
                        "patient_id": c_pat["patient_id"],
                        "symptoms_recorded": c_sym,
                        "clinical_observations": c_obs,
                        "doctor_notes": c_notes,
                        "follow_up_recommendation": c_fu,
                    },
                )
                if ok_cn:
                    st.success("Consultation note saved.")
                    st.rerun()
                else:
                    st.error(err_cn)
    else:
        st.info("Assign and obtain consent from a patient before creating consultation notes.")

    ok_cl, c_list, _ = api_get("/api/doctor/consultations", timeout=10)
    if ok_cl and c_list:
        st.markdown("#### Previous Consultation Notes")
        for cn in c_list:
            with st.expander(f"📝 {cn['patient_name']} — {cn['consultation_date']} (Note #{cn['note_id']})"):
                st.markdown(f"**Observations:** {cn['clinical_observations']}")
                st.markdown(f"**Doctor Notes:** {cn['doctor_notes']}")
                st.markdown(f"**Follow-up:** {cn.get('follow_up_recommendation') or 'None'}")
