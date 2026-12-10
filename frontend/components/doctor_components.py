"""
Reusable UI Components for the Doctor Portal.
"""

from typing import Any, Dict
import streamlit as st
from frontend.components.style import get_theme_colors


def _format_doctor_name(name: str) -> str:
    clean = (name or "N/A").strip()
    return clean if clean.lower().startswith("dr.") else f"Dr. {clean}"


def render_doctor_status_banner(profile: Dict[str, Any]) -> None:
    colors = get_theme_colors()
    status_val = profile.get("verification_status", "pending")
    reason = profile.get("decision_reason") or ""
    doc_name = _format_doctor_name(profile.get("name", "N/A"))
    if status_val == "approved":
        badge = "<span class='hc-badge hc-badge-green'>VERIFIED &amp; APPROVED</span>"
        msg = f"{doc_name} ({profile.get('specialization')}) is authorized to request patient consent and record consultations."
        border = colors["success"]
    elif status_val == "pending":
        badge = "<span class='hc-badge hc-badge-amber'>PENDING ADMIN APPROVAL</span>"
        msg = "Submitted credentials have not been verified yet. Patient record access and consultations remain locked until an administrator approves your account."
        border = colors["warning"]
    else:
        badge = f"<span class='hc-badge hc-badge-red'>{status_val.upper()}</span>"
        msg = reason or "Access restricted by administrator."
        border = colors["danger"]

    st.markdown(
        f"""
        <div class="hc-card" style="border-left: 5px solid {border}; padding: 1rem 1.25rem;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <strong style="font-size:1rem; color:{colors['text_primary']};">Doctor Verification Status</strong>
                {badge}
            </div>
            <p style="margin:0.45rem 0 0 0; font-size:0.88rem; color:{colors['text_secondary']};">{msg}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_doctor_profile_card(profile: Dict[str, Any]) -> None:
    colors = get_theme_colors()
    doc_name = _format_doctor_name(profile.get("name", "N/A"))
    st.markdown(
        f"""
        <div class="hc-card">
            <h3 style="margin-top:0;">👨‍⚕️ {doc_name}</h3>
            <p style="color:{colors['text_secondary']}; margin:0.2rem 0 0.7rem 0;">
                {profile.get('qualification')} &bull; <strong>{profile.get('specialization')}</strong>
            </p>
            <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap:0.75rem; font-size:0.86rem;">
                <div><strong>Reg. Number:</strong> {profile.get('registration_number')}</div>
                <div><strong>Authority:</strong> {profile.get('registration_authority')}</div>
                <div><strong>Experience:</strong> {profile.get('experience_years')} years</div>
                <div><strong>Contact:</strong> {profile.get('contact_number')}</div>
                <div><strong>Clinic:</strong> {profile.get('clinic_address')}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
