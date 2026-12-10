"""
Reusable UI Components for the Admin Portal.
"""

import streamlit as st
from frontend.components.metric_card import render_metric_card


def render_admin_kpis(dash: dict) -> None:
    r1 = st.columns(4)
    with r1[0]:
        render_metric_card("Total Users", str(dash.get("total_users", 0)), f"Patients: {dash.get('total_patients', 0)} | Doctors: {dash.get('total_doctors', 0)}", "👥")
    with r1[1]:
        render_metric_card("Pending Doctors", str(dash.get("pending_doctor_approvals", 0)), f"Approved: {dash.get('approved_doctors', 0)} | Suspended: {dash.get('suspended_doctors', 0)}", "🩺")
    with r1[2]:
        render_metric_card("Active Assignments", str(dash.get("active_assignments", 0)), "With patient consent", "🤝")
    with r1[3]:
        render_metric_card("Hospitals", str(dash.get("total_hospitals", 0)), f"Demo: {dash.get('demo_hospitals', 0)} | Verified: {dash.get('verified_hospitals', 0)}", "🏥")
