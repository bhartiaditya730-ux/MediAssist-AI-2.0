"""
Global Design System & Light/Dark Theme Tokens for MediAssist AI.
Inspired by Apple, Linear, and Material Design principles with accessible contrast.
"""

from typing import Dict
import streamlit as st

LIGHT_THEME: Dict[str, str] = {
    "primary": "#2563EB",
    "secondary": "#0F766E",
    "accent": "#22D3EE",
    "dark_blue": "#1D4ED8",
    "light_blue": "#EFF6FF",
    "background": "#F8FAFC",
    "card": "#FFFFFF",
    "surface_alt": "#F1F5F9",
    "text_primary": "#172554",
    "text_secondary": "#64748B",
    "border": "#E2E8F0",
    "success": "#16A34A",
    "success_bg": "#ECFDF5",
    "success_fg": "#065F46",
    "warning": "#D97706",
    "warning_bg": "#FFFBEB",
    "warning_fg": "#92400E",
    "danger": "#DC2626",
    "danger_bg": "#FEF2F2",
    "danger_fg": "#991B1B",
    "badge_gray_bg": "#F1F5F9",
    "badge_gray_fg": "#475569",
    "shadow": "0 1px 3px rgba(15, 23, 42, 0.05), 0 4px 14px rgba(15, 23, 42, 0.04)",
    "shadow_hover": "0 6px 20px rgba(37, 99, 235, 0.12)",
}

DARK_THEME: Dict[str, str] = {
    "primary": "#3B82F6",
    "secondary": "#14B8A6",
    "accent": "#22D3EE",
    "dark_blue": "#60A5FA",
    "light_blue": "#1E3A5F",
    "background": "#0B1220",
    "card": "#14243A",
    "surface_alt": "#1E293B",
    "text_primary": "#F1F5F9",
    "text_secondary": "#94A3B8",
    "border": "#1E3A5F",
    "success": "#22C55E",
    "success_bg": "#064E3B",
    "success_fg": "#6EE7B7",
    "warning": "#F59E0B",
    "warning_bg": "#451A03",
    "warning_fg": "#FCD34D",
    "danger": "#EF4444",
    "danger_bg": "#450A0A",
    "danger_fg": "#FCA5A5",
    "badge_gray_bg": "#1E293B",
    "badge_gray_fg": "#CBD5E1",
    "shadow": "0 2px 10px rgba(0, 0, 0, 0.35)",
    "shadow_hover": "0 8px 24px rgba(34, 211, 238, 0.14)",
}

# Backward-compatible export for modules importing COLORS directly
COLORS = LIGHT_THEME


def get_theme_mode() -> str:
    """Return active UI theme ('light' or 'dark')."""
    mode = (st.session_state.get("ui_theme") or "light").lower()
    return "dark" if mode == "dark" else "light"


def get_theme_colors() -> Dict[str, str]:
    """Return active theme token dictionary."""
    return DARK_THEME if get_theme_mode() == "dark" else LIGHT_THEME


def inject_global_css() -> None:
    """Inject consistent light/dark design system styling across all pages."""
    c = get_theme_colors()
    is_dark = get_theme_mode() == "dark"
    st.markdown(
        f"""
        <style>
        :root {{
            --ma-primary: {c['primary']};
            --ma-secondary: {c['secondary']};
            --ma-accent: {c['accent']};
            --ma-bg: {c['background']};
            --ma-surface: {c['card']};
            --ma-surface-alt: {c['surface_alt']};
            --ma-text: {c['text_primary']};
            --ma-muted: {c['text_secondary']};
            --ma-border: {c['border']};
        }}

        /* Hide default Streamlit multipage sidebar nav so custom nav controls active state */
        [data-testid="stSidebarNav"] {{
            display: none !important;
        }}

        html, body, [class*="css"] {{
            font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Roboto, sans-serif;
            color: {c['text_primary']};
        }}

        .stApp {{
            background-color: {c['background']};
            color: {c['text_primary']};
        }}

        [data-testid="stHeader"] {{
            background-color: transparent !important;
        }}

        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.75rem;
            max-width: 1320px;
        }}

        /* Accessible focus indicator */
        button:focus-visible, a:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible {{
            outline: 2px solid {c['accent']} !important;
            outline-offset: 2px !important;
        }}

        /* Sidebar Styling */
        [data-testid="stSidebar"] {{
            background-color: {c['card']};
            border-right: 1px solid {c['border']};
        }}

        [data-testid="stSidebar"] * {{
            color: {c['text_primary']};
        }}

        [data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {{
            border-radius: 10px;
            padding: 0.46rem 0.75rem;
            margin-bottom: 0.16rem;
            transition: background-color 0.15s ease, color 0.15s ease, transform 0.15s ease;
            font-weight: 500;
            color: {c['text_primary']};
        }}

        [data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {{
            background-color: {c['light_blue']};
            color: {c['dark_blue']};
            transform: translateX(2px);
        }}

        /* Typography */
        h1, h2, h3, h4, .hc-title {{
            font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', sans-serif;
            color: {c['text_primary']};
            letter-spacing: -0.02em;
            font-weight: 700;
        }}

        p, li, label, .stMarkdown, .stCaption {{
            color: {c['text_primary']};
        }}

        .stCaption, [data-testid="stCaptionContainer"] * {{
            color: {c['text_secondary']} !important;
        }}

        /* Reusable Cards */
        .hc-card {{
            background-color: {c['card']};
            border: 1px solid {c['border']};
            border-radius: 14px;
            padding: 1.2rem 1.35rem;
            box-shadow: {c['shadow']};
            margin-bottom: 1rem;
            color: {c['text_primary']};
        }}

        .hc-card-hover {{
            transition: transform 0.16s ease, box-shadow 0.18s ease, border-color 0.18s ease;
        }}

        .hc-card-hover:hover {{
            transform: translateY(-2px);
            box-shadow: {c['shadow_hover']};
            border-color: {c['primary']};
        }}

        /* Page Header Banner */
        .hc-header {{
            background-color: {c['card']};
            border: 1px solid {c['border']};
            border-left: 4px solid {c['primary']};
            border-radius: 14px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1.25rem;
            box-shadow: {c['shadow']};
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 1rem;
        }}

        .hc-header-title {{
            font-size: 1.5rem;
            font-weight: 700;
            color: {c['text_primary']};
            margin: 0;
            line-height: 1.25;
            letter-spacing: -0.025em;
        }}

        .hc-header-sub {{
            color: {c['text_secondary']};
            font-size: 0.92rem;
            margin: 0.28rem 0 0 0;
        }}

        /* Badges */
        .hc-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.26rem 0.72rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
            line-height: 1.2;
        }}
        .hc-badge-blue {{
            background-color: {c['light_blue']};
            color: {c['dark_blue']};
        }}
        .hc-badge-green {{
            background-color: {c['success_bg']};
            color: {c['success_fg']};
        }}
        .hc-badge-amber {{
            background-color: {c['warning_bg']};
            color: {c['warning_fg']};
        }}
        .hc-badge-red {{
            background-color: {c['danger_bg']};
            color: {c['danger_fg']};
        }}
        .hc-badge-gray {{
            background-color: {c['badge_gray_bg']};
            color: {c['badge_gray_fg']};
        }}

        /* KPI Metric Cards */
        .hc-kpi {{
            background-color: {c['card']};
            border: 1px solid {c['border']};
            border-radius: 14px;
            padding: 1.1rem 1.25rem;
            box-shadow: {c['shadow']};
            height: 100%;
            transition: transform 0.16s ease, box-shadow 0.16s ease;
        }}
        .hc-kpi:hover {{
            transform: translateY(-1px);
            box-shadow: {c['shadow_hover']};
        }}
        .hc-kpi-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.55rem;
        }}
        .hc-kpi-label {{
            font-size: 0.78rem;
            font-weight: 600;
            color: {c['text_secondary']};
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        .hc-kpi-icon {{
            width: 34px;
            height: 34px;
            border-radius: 10px;
            background-color: {c['light_blue']};
            color: {c['dark_blue']};
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 1.05rem;
        }}
        .hc-kpi-value {{
            font-size: 1.62rem;
            font-weight: 700;
            color: {c['text_primary']};
            line-height: 1.15;
            letter-spacing: -0.02em;
        }}
        .hc-kpi-sub {{
            font-size: 0.79rem;
            color: {c['text_secondary']};
            margin-top: 0.35rem;
        }}

        /* Buttons */
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {{
            background-color: {c['primary']} !important;
            border-color: {c['primary']} !important;
            color: #FFFFFF !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.5rem 1.15rem !important;
            transition: background-color 0.15s ease, transform 0.12s ease !important;
        }}
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover {{
            background-color: {c['dark_blue']} !important;
            border-color: {c['dark_blue']} !important;
            transform: translateY(-1px);
        }}
        .stButton > button,
        .stFormSubmitButton > button,
        .stDownloadButton > button {{
            border-radius: 10px !important;
            font-weight: 500 !important;
            min-height: 2.5rem;
            border-color: {c['border']} !important;
            {"background-color: " + c['surface_alt'] + " !important; color: " + c['text_primary'] + " !important;" if is_dark else ""}
        }}

        /* Reusable Empty State */
        .hc-empty-state {{
            background-color: {c['card']};
            border: 1px dashed {c['border']};
            border-radius: 14px;
            padding: 1.4rem 1.25rem;
            text-align: center;
            color: {c['text_secondary']};
            margin-bottom: 1rem;
        }}
        .hc-empty-title {{
            font-size: 1rem;
            font-weight: 600;
            color: {c['text_primary']};
            margin-bottom: 0.25rem;
        }}

        /* Form & Input Containers */
        [data-testid="stForm"] {{
            background-color: {c['card']};
            border: 1px solid {c['border']};
            border-radius: 14px;
            padding: 1.25rem 1.35rem;
            box-shadow: {c['shadow']};
        }}

        {"[data-baseweb='input'], [data-baseweb='select'] > div, textarea { background-color: " + c['surface_alt'] + " !important; color: " + c['text_primary'] + " !important; border-color: " + c['border'] + " !important; }" if is_dark else ""}
        {"[data-testid='stExpander'] { background-color: " + c['card'] + " !important; border-color: " + c['border'] + " !important; border-radius: 12px !important; }" if is_dark else ""}

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.35rem;
            background-color: {c['card']};
            padding: 0.35rem;
            border-radius: 12px;
            border: 1px solid {c['border']};
            flex-wrap: wrap;
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px;
            padding: 0.45rem 0.9rem;
            font-weight: 500;
            color: {c['text_secondary']};
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {c['light_blue']} !important;
            color: {c['dark_blue']} !important;
            font-weight: 600 !important;
        }}

        /* Active Sidebar Nav Item Highlight */
        .hc-nav-active {{
            background-color: {c['light_blue']};
            border-left: 4px solid {c['primary']};
            border-radius: 8px;
            padding: 0.48rem 0.75rem;
            margin-bottom: 0.2rem;
            color: {c['dark_blue']};
            font-weight: 600;
            font-size: 0.92rem;
        }}

        /* Responsive adjustments for tablet & mobile */
        @media (max-width: 768px) {{
            .block-container {{
                padding-left: 0.95rem;
                padding-right: 0.95rem;
            }}
            .hc-header {{
                padding: 1rem;
            }}
            .hc-header-title {{
                font-size: 1.25rem;
            }}
            .hc-kpi-value {{
                font-size: 1.38rem;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
