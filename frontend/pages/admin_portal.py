"""
Admin Portal Page
Accessible strictly to authenticated users with role='admin' verified by backend RBAC.
"""

import pandas as pd
import streamlit as st
from frontend.components import (
    api_delete,
    api_get,
    api_patch,
    api_post,
    inject_global_css,
    render_empty_state,
    render_page_header,
    render_sidebar,
    safe_page_link,
)
from frontend.components.admin_components import render_admin_kpis

st.set_page_config(
    page_title="Admin Portal | MediAssist AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="admin_portal")

render_page_header(
    title="Administrator Governance Portal",
    subtitle="User management, doctor credential verification, hospital curation, RAG knowledge base, ML governance, and audit logs.",
    badge_text="Admin Restricted",
    badge_tone="red",
)

if not st.session_state.get("user_id") or not st.session_state.get("auth_token"):
    st.error("Please sign in with an administrator account.")
    safe_page_link("pages/login.py", label="Sign In", icon="🔑")
    st.stop()

if st.session_state.get("user_role") != "admin":
    st.error("Access denied: Administrator role required.")
    st.stop()

with st.spinner("Loading administrator governance dashboard..."):
    ok_d, dash, err_d = api_get("/api/admin/dashboard", timeout=10)
if not ok_d or not isinstance(dash, dict):
    st.error(err_d or "Failed to load admin dashboard.")
    st.stop()

render_admin_kpis(dash)
flash = st.session_state.pop("admin_flash", None)
if flash:
    kind, msg = flash
    if kind == "success":
        st.success(msg)
    elif kind == "warning":
        st.warning(msg)
    else:
        st.error(msg)
st.markdown("")

t_users, t_docs, t_hosp, t_kb, t_ml, t_audit = st.tabs([
    "👥 Users",
    "👨‍⚕️ Doctor Verification",
    "🏥 Hospitals",
    "📚 Chatbot Knowledge",
    "📈 ML Governance",
    "📜 Audit Logs",
])

with t_users:
    c1, c2 = st.columns([2, 1])
    with c1:
        u_search = st.text_input("Search users", placeholder="Name or email...")
    with c2:
        u_role = st.selectbox("Filter by role", ["all", "patient", "doctor", "admin"])
    ok_u, users_list, err_u = api_get("/api/admin/users", params={"search": u_search, "role": u_role}, timeout=10)
    if not ok_u:
        st.error(err_u or "Failed to load user directory.")
    elif users_list:
        st.dataframe(pd.DataFrame(users_list), width="stretch", hide_index=True)
        sel_uid = st.selectbox("Select User ID to Toggle Status", [u["user_id"] for u in users_list])
        c_a, c_b = st.columns(2)
        with c_a:
            if st.button("Activate Account", key="act_u_btn", width="stretch"):
                ok_p, _, _, err_p = api_patch(f"/api/admin/users/{sel_uid}/status", {"is_active": True})
                st.session_state["admin_flash"] = ("success", f"User #{sel_uid} activated.") if ok_p else ("error", err_p or "Activation failed.")
                st.rerun()
        with c_b:
            if st.button("Deactivate Account", key="deact_u_btn", width="stretch"):
                ok_p, _, _, err_p = api_patch(f"/api/admin/users/{sel_uid}/status", {"is_active": False})
                st.session_state["admin_flash"] = ("warning", f"User #{sel_uid} deactivated.") if ok_p else ("error", err_p or "Deactivation failed.")
                st.rerun()
    else:
        render_empty_state("No Matching Users", "Try clearing your search filter or selecting 'all' roles.", icon="👥")

with t_docs:
    ok_dl, doc_list, err_dl = api_get("/api/admin/doctors/pending", timeout=10)
    if not ok_dl:
        st.error(err_dl or "Failed to load registered doctor profiles.")
    elif doc_list:
        for d in doc_list:
            with st.expander(f"👨‍⚕️ {d['name']} ({d['specialization']}) — Status: {d['verification_status'].upper()}"):
                st.write(f"Email: {d['email']} | Qualification: {d['qualification']} | Reg #: {d['registration_number']} ({d['registration_authority']})")
                reason = st.text_input("Decision Reason", key=f"doc_rsn_{d['doctor_id']}")
                c1, c2, c3 = st.columns(3)
                with c1:
                    if st.button("✅ Approve", key=f"doc_app_{d['doctor_id']}", type="primary", width="stretch"):
                        ok_da, _, _, err_da = api_post(f"/api/admin/doctors/{d['doctor_id']}/approve", {"reason": reason})
                        st.session_state["admin_flash"] = ("success", f"Doctor #{d['doctor_id']} approved.") if ok_da else ("error", err_da or "Approval failed.")
                        st.rerun()
                with c2:
                    if st.button("❌ Reject", key=f"doc_rej_{d['doctor_id']}", width="stretch"):
                        ok_dr, _, _, err_dr = api_post(f"/api/admin/doctors/{d['doctor_id']}/reject", {"reason": reason})
                        st.session_state["admin_flash"] = ("warning", f"Doctor #{d['doctor_id']} rejected.") if ok_dr else ("error", err_dr or "Rejection failed.")
                        st.rerun()
                with c3:
                    if st.button("⏸️ Suspend", key=f"doc_sus_{d['doctor_id']}", width="stretch"):
                        ok_ds, _, _, err_ds = api_post(f"/api/admin/doctors/{d['doctor_id']}/suspend", {"reason": reason})
                        st.session_state["admin_flash"] = ("warning", f"Doctor #{d['doctor_id']} suspended.") if ok_ds else ("error", err_ds or "Suspension failed.")
                        st.rerun()
    else:
        render_empty_state("No Doctor Profiles", "Doctor verification requests will appear here once doctors register.", icon="👨‍⚕️")

with t_hosp:
    with st.form("admin_add_hosp_form"):
        st.markdown("#### Add Hospital Listing")
        c1, c2, c3 = st.columns(3)
        with c1:
            h_name = st.text_input("Hospital Name")
            h_addr = st.text_input("Address")
        with c2:
            h_city = st.text_input("City")
            h_spec = st.text_input("Specialties")
        with c3:
            h_src = st.text_input("Source Name")
            h_em = st.checkbox("Emergency Services Flag")
        if st.form_submit_button("Add Hospital", type="primary", width="stretch"):
            ok_ah, _, _, err_ah = api_post(
                "/api/admin/hospitals",
                {"name": h_name, "address": h_addr, "city": h_city, "specialties": h_spec, "source_name": h_src, "emergency_services": h_em},
            )
            st.success("Hospital added.") if ok_ah else st.error(err_ah)

with t_kb:
    ok_kb, kb_docs, _ = api_get("/api/admin/chatbot/documents", timeout=10)
    if ok_kb and kb_docs:
        st.dataframe(pd.DataFrame(kb_docs)[["doc_id", "title", "organization", "topic", "retrieved_date"]], width="stretch", hide_index=True)
    if st.button("🔄 Trigger FAISS Re-Ingestion", type="primary"):
        ok_ri, _, res_ri, err_ri = api_post("/api/admin/chatbot/reingest", {})
        st.success(f"Re-ingested: {res_ri}") if ok_ri else st.error(err_ri)

with t_ml:
    ok_ml, exps, _ = api_get("/api/admin/ml-governance/experiments", timeout=10)
    if ok_ml and exps:
        rows = [
            {
                "ID": e["experiment_id"],
                "Dataset": e["dataset_name"],
                "Algorithm": e["algorithm_name"],
                "CV F1": e["metrics"].get("cv_mean"),
                "Test F1": e["metrics"].get("f1_score"),
                "Decision": e.get("decision") or "unreviewed",
            }
            for e in exps
        ]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        sel_exp = st.selectbox("Experiment ID", [e["experiment_id"] for e in exps])
        dec = st.selectbox("Governance Decision", ["approved_candidate", "needs_review", "rejected"])
        notes = st.text_input("Review Notes")
        if st.button("Record Governance Decision", type="primary"):
            ok_gd, _, _, err_gd = api_post(f"/api/admin/ml-governance/{sel_exp}/decision", {"decision": dec, "review_notes": notes})
            st.success("Recorded.") if ok_gd else st.error(err_gd)
    else:
        render_empty_state("No ML Experiments", "Run experiments on the ML Model Comparison page to review candidates here.", icon="📈")

with t_audit:
    ok_al, logs, _ = api_get("/api/admin/audit-logs", timeout=10)
    if ok_al and logs:
        df_logs = pd.DataFrame(logs)
        af1, af2, af3 = st.columns([1, 1, 1.5])
        with af1:
            roles_avail = ["All"] + sorted(df_logs["actor_role"].dropna().astype(str).unique().tolist()) if "actor_role" in df_logs.columns else ["All"]
            sel_role = st.selectbox("Filter by Role", roles_avail, key="audit_role_filter")
        with af2:
            actions_avail = ["All"] + sorted(df_logs["action"].dropna().astype(str).unique().tolist()) if "action" in df_logs.columns else ["All"]
            sel_action = st.selectbox("Filter by Action", actions_avail, key="audit_action_filter")
        with af3:
            q_audit = st.text_input("Search Audit Logs", placeholder="Filter by target, action, or status...", key="audit_search")

        if sel_role != "All" and "actor_role" in df_logs.columns:
            df_logs = df_logs[df_logs["actor_role"].astype(str) == sel_role]
        if sel_action != "All" and "action" in df_logs.columns:
            df_logs = df_logs[df_logs["action"].astype(str) == sel_action]
        if q_audit.strip():
            mask = df_logs.astype(str).apply(lambda col: col.str.contains(q_audit.strip(), case=False, na=False)).any(axis=1)
            df_logs = df_logs[mask]

        st.dataframe(df_logs, width="stretch", hide_index=True)
        st.download_button(
            "⬇️ Export Filtered Audit Logs (CSV)",
            data=df_logs.to_csv(index=False).encode("utf-8"),
            file_name="audit_logs_filtered.csv",
            mime="text/csv",
        )
    else:
        render_empty_state("No Audit Logs", "Security and governance events will appear here automatically.", icon="📜")
