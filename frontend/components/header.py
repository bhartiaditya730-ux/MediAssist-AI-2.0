"""
Reusable Page Header Component.
"""

from typing import Optional
import streamlit as st
from frontend.components.style import COLORS


def render_page_header(
    title: str,
    subtitle: str,
    badge_text: Optional[str] = None,
    badge_tone: str = "blue",
) -> None:
    """Render a consistent Healthcare SaaS page header banner."""
    badge_class = {
        "blue": "hc-badge-blue",
        "green": "hc-badge-green",
        "amber": "hc-badge-amber",
        "red": "hc-badge-red",
        "gray": "hc-badge-gray",
    }.get(badge_tone, "hc-badge-blue")

    badge_html = (
        f"<span class='hc-badge {badge_class}'>{badge_text}</span>"
        if badge_text
        else ""
    )

    st.markdown(
        f"""
        <div class="hc-header">
            <div>
                <h1 class="hc-header-title">{title}</h1>
                <p class="hc-header-sub">{subtitle}</p>
            </div>
            <div>{badge_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
