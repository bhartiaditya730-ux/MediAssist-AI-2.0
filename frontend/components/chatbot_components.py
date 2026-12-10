"""
Reusable UI Components for the AI Healthcare Chatbot Page.
"""

from typing import Any, Dict, List
import streamlit as st
from frontend.components.style import get_theme_colors


def render_chatbot_mode_banner(health_info: Dict[str, Any]) -> None:
    """Display whether the chatbot is running in Live Gemini/LLM or Retrieval-Only Fallback mode."""
    mode = health_info.get("mode", "retrieval_fallback")
    provider = health_info.get("provider", "retrieval_fallback")
    kb_ready = health_info.get("vectorstore_ready", False)
    config_err = health_info.get("config_error")
    if mode == "live_llm":
        model_name = health_info.get("model") or "Configured LLM"
        label = "Live Gemini AI + RAG Mode" if provider == "gemini" else "Live LLM + RAG Mode"
        st.success(f"🟢 **{label}** active (`{model_name}`)")
    else:
        kb_msg = "FAISS Knowledge Base Ready" if kb_ready else "Knowledge Base Not Ingested"
        err_suffix = f" ({config_err})" if config_err else ""
        st.info(
            f"🔵 **Retrieval-Only Fallback Mode** ({kb_msg}){err_suffix} — "
            "Responses are grounded directly in retrieved passages from WHO, CDC, NIH, and MedlinePlus."
        )


def render_chat_sources(sources: List[Dict[str, Any]]) -> None:
    """Render verified source references under an assistant response."""
    if not sources:
        return
    colors = get_theme_colors()
    with st.expander(f"📚 Source References ({len(sources)})", expanded=False):
        for src in sources:
            title = src.get("title", "Reference")
            org = src.get("organization", "")
            url = src.get("source_url", "")
            rdate = src.get("retrieved_date", "")
            score = src.get("relevance_score")
            score_txt = f"Relevance: {score:.2f}" if score is not None else "Retrieved Passage"
            st.markdown(
                f"<div class='hc-card' style='padding:0.7rem 0.9rem; margin-bottom:0.45rem; background:{colors['light_blue']};'>"
                f"<div style='display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.35rem;'>"
                f"<strong>{title}</strong> <span class='hc-badge hc-badge-blue'>{org or 'Reference'} &bull; {score_txt}</span></div>"
                f"<div style='font-size:0.8rem; color:{colors['text_secondary']}; margin-top:0.25rem;'>"
                f"Source: <a href='{url}' target='_blank'>{url}</a> | Retrieved: {rdate}</div></div>",
                unsafe_allow_html=True,
            )


def render_chat_message(msg: Dict[str, Any]) -> None:
    """Render a user or assistant chat bubble with optional source references."""
    role = msg.get("role", "assistant")
    content = msg.get("message_content") or msg.get("reply") or ""
    sources = msg.get("source_metadata") or msg.get("sources") or []
    created_at = msg.get("created_at", "")

    if role == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(f"<span class='hc-badge hc-badge-gray'>You</span>", unsafe_allow_html=True)
            st.markdown(content)
            if created_at:
                st.caption(created_at)
    else:
        with st.chat_message("assistant", avatar="🩺"):
            mode = msg.get("mode")
            mode_badge = ""
            if mode == "live_llm":
                mode_badge = " <span class='hc-badge hc-badge-green'>Live Gemini AI</span>"
            elif mode == "retrieval_fallback":
                mode_badge = " <span class='hc-badge hc-badge-amber'>Retrieval Fallback</span>"
            st.markdown(
                f"<span class='hc-badge hc-badge-blue'>MediAssist AI &bull; RAG Assistant</span>{mode_badge}",
                unsafe_allow_html=True,
            )
            st.markdown(content)
            render_chat_sources(sources)
            if created_at:
                st.caption(created_at)
