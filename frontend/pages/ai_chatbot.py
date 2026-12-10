"""
AI Healthcare Chatbot Page
Authenticated RAG-powered healthcare educational assistant connected to MySQL chat history
and the user's authorized ML prediction records.
"""

import requests
import streamlit as st
from frontend.components import (
    BACKEND_URL,
    COLORS,
    api_delete,
    api_get,
    api_post,
    inject_global_css,
    render_page_header,
    render_sidebar,
    safe_page_link,
)
from frontend.components.chatbot_components import (
    render_chat_message,
    render_chatbot_mode_banner,
)

st.set_page_config(
    page_title="AI Healthcare Chatbot | MediAssist AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="chatbot")

render_page_header(
    title="AI Healthcare Assistant (RAG)",
    subtitle="Ask educational health questions grounded in WHO, CDC, NIH & MedlinePlus, or explain your saved ML screening results.",
    badge_text="Educational Assistant",
    badge_tone="blue",
)

if not st.session_state.get("user_id"):
    st.error("Please sign in first to access the AI Healthcare Chatbot and your private conversation history.")
    safe_page_link("pages/login.py", label="Sign In to Continue", icon="🔑")
    st.stop()

user_id = st.session_state.user_id

# Check chatbot backend health & mode
ok_health, health_data, err_health = api_get("/api/chatbot/health", timeout=5)
if ok_health and isinstance(health_data, dict):
    render_chatbot_mode_banner(health_data)
else:
    st.warning(f"Chatbot backend status unavailable: {err_health or 'Offline'}")

# Initialize active chat session in session_state
if "active_chat_session_id" not in st.session_state:
    st.session_state.active_chat_session_id = None

# Fetch user's sessions
ok_sess, sessions, err_sess = api_get("/api/chatbot/sessions", params={"user_id": user_id}, timeout=8)
sessions = sessions if ok_sess and isinstance(sessions, list) else []

col_hist, col_chat = st.columns([1.05, 2.55], gap="large")

# ==============================================================================
# LEFT COLUMN: CONVERSATION HISTORY & NEW CHAT
# ==============================================================================
with col_hist:
    st.markdown(
        f"<div class='hc-card'><strong style='color:{COLORS['text_primary']};'>💬 Conversations</strong></div>",
        unsafe_allow_html=True,
    )
    if st.button("➕ New Conversation", type="primary", width="stretch", key="btn_new_chat"):
        ok_new, _, new_data, err_new = api_post(
            "/api/chatbot/sessions",
            {"user_id": user_id, "session_title": "New Health Consultation"},
        )
        if ok_new and isinstance(new_data, dict):
            st.session_state.active_chat_session_id = new_data.get("session_id")
            st.rerun()
        else:
            st.error(err_new or "Could not create a new conversation.")

    if not sessions:
        st.info("No saved conversations yet. Ask a question to start one!")
    else:
        for sess in sessions:
            sid = sess["session_id"]
            title = sess.get("session_title", f"Session #{sid}")
            is_active = sid == st.session_state.active_chat_session_id
            c_sel, c_del = st.columns([4, 1])
            with c_sel:
                btn_label = f"🟢 {title}" if is_active else f"💬 {title}"
                if st.button(btn_label, key=f"sel_sess_{sid}", width="stretch"):
                    st.session_state.active_chat_session_id = sid
                    st.rerun()
            with c_del:
                if st.button("🗑️", key=f"del_sess_{sid}", help="Delete conversation"):
                    ok_del, _, _, err_del = api_delete(
                        f"/api/chatbot/sessions/{sid}",
                        params={"user_id": user_id},
                        timeout=8,
                    )
                    if ok_del:
                        if st.session_state.active_chat_session_id == sid:
                            st.session_state.active_chat_session_id = None
                        st.rerun()
                    else:
                        st.error(err_del or "Failed to delete conversation.")

    st.markdown("---")
    st.markdown("**Quick Sample Prompts:**")
    sample_prompts = [
        "What is diabetes?",
        "Explain the difference between Type 1 and Type 2 diabetes.",
        "What precautions help maintain healthy blood pressure?",
        "Explain my latest diabetes prediction.",
        "What is BMI?",
    ]
    for idx, sp in enumerate(sample_prompts):
        if st.button(sp, key=f"quick_prompt_{idx}", width="stretch"):
            st.session_state.pending_quick_prompt = sp

# ==============================================================================
# RIGHT COLUMN: CHAT INTERFACE
# ==============================================================================
with col_chat:
    # Auto-select latest session if none active and sessions exist
    if st.session_state.active_chat_session_id is None and sessions:
        st.session_state.active_chat_session_id = sessions[0]["session_id"]

    active_sid = st.session_state.active_chat_session_id
    last_warn = st.session_state.pop("chatbot_last_warning", None)
    if last_warn:
        st.warning(last_warn)
    last_q = st.session_state.get("chatbot_last_query")
    if last_warn and last_q:
        if st.button("🔄 Retry Last Question", key="btn_retry_last_chat"):
            st.session_state.pending_quick_prompt = last_q
            st.rerun()
    messages = []
    if active_sid is not None:
        ok_m, m_data, err_m = api_get(
            f"/api/chatbot/sessions/{active_sid}",
            params={"user_id": user_id},
            timeout=8,
        )
        if ok_m and isinstance(m_data, dict):
            messages = m_data.get("messages", [])
        elif err_m:
            st.session_state.active_chat_session_id = None
            active_sid = None

    chat_container = st.container(border=True)
    with chat_container:
        if not messages:
            st.markdown(
                f"""
                <div style="padding:1rem 0.5rem; color:{COLORS['text_secondary']};">
                    <strong style="color:{COLORS['text_primary']}; font-size:1.05rem;">👋 Welcome to MediAssist AI Chat</strong><br>
                    Ask general healthcare questions (e.g., <em>"What is diabetes?"</em>, <em>"What is BMI?"</em>)
                    or ask me to explain your saved screening results (e.g., <em>"Explain my latest heart disease prediction."</em>).
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            for msg in messages:
                render_chat_message(msg)

    # Message input form at bottom (with Send button)
    default_q = st.session_state.pop("pending_quick_prompt", "")
    if default_q:
        st.session_state["chatbot_input_nonce"] = st.session_state.get("chatbot_input_nonce", 0) + 1
    input_key = f"chatbot_input_{st.session_state.get('chatbot_input_nonce', 0)}"
    with st.form("chatbot_send_form", clear_on_submit=True):
        c_in, c_btn = st.columns([5, 1])
        with c_in:
            user_query = st.text_input(
                "Ask a healthcare question",
                value=default_q,
                key=input_key,
                placeholder="Type your healthcare question or ask about your latest prediction...",
                label_visibility="collapsed",
            )
        with c_btn:
            send_clicked = st.form_submit_button("Send ➤", type="primary", width="stretch")

    if send_clicked:
        if not user_query or not user_query.strip():
            st.warning("Please enter a question before sending.")
        else:
            st.session_state["chatbot_last_query"] = user_query.strip()
            with st.spinner("Retrieving trusted sources and preparing response..."):
                ok_c, status_c, resp_c, err_c = api_post(
                    "/api/chatbot/chat",
                    {
                        "user_id": user_id,
                        "message": user_query.strip(),
                        "session_id": active_sid,
                    },
                    timeout=35,
                )
            if ok_c and isinstance(resp_c, dict):
                st.session_state.active_chat_session_id = resp_c.get("session_id")
                if resp_c.get("llm_error"):
                    st.session_state["chatbot_last_warning"] = resp_c["llm_error"]
                st.rerun()
            else:
                st.error(err_c or f"Chatbot error (HTTP {status_c}). Please try again.")

    st.warning(
        "**Medical Disclaimer:** MediAssist AI provides general educational health information and plain-language "
        "explanations of your saved ML screening estimates. It is not a doctor and cannot diagnose conditions or prescribe treatments."
    )
