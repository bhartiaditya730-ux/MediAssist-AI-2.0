"""
Transformer-Based Healthcare NLP Page (PubMedBERT)
Demonstrates biomedical text classification, BIO NER with subword span reconstruction,
hybrid Task 16 contextual negation/temporal analysis, and side-by-side comparison.
"""

import html
import pandas as pd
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
    page_title="Transformer Healthcare NLP | MediAssist AI",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="transformer_nlp")

render_page_header(
    title="Transformer-Based Healthcare NLP (PubMedBERT)",
    subtitle="Fine-tuned PubMedBERT biomedical text classification & BIO NER combined with Task 16 contextual negation and temporal rules.",
    badge_text="Candidate Isolated",
    badge_tone="blue",
)

st.info(
    "Educational Research Prototype: Uses `microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext` "
    "fine-tuned on public BC5CDR data (`Disease`, `Chemical`). Does not diagnose diseases or replace clinical advice."
)

if not st.session_state.get("user_id"):
    st.error("Please sign in first to access the Transformer Healthcare NLP module.")
    safe_page_link("pages/login.py", label="Sign In to Continue", icon="🔑")
    st.stop()

user_id = st.session_state.user_id

if "tr_nlp_text" not in st.session_state:
    st.session_state.tr_nlp_text = "I have severe headache and fever for three days, but I do not have a cough."
if "tr_nlp_cmp" not in st.session_state:
    st.session_state.tr_nlp_cmp = None


def _render_highlighted_entities(text: str, entities: list) -> str:
    """Highlight character spans returned by PubMedBERT BIO NER."""
    if not entities:
        return f"<div class='hc-card'>{html.escape(text)}</div>"
    sorted_ents = sorted(entities, key=lambda e: e["start_char"])
    out_parts = []
    cursor = 0
    for ent in sorted_ents:
        s, e = ent["start_char"], ent["end_char"]
        if s < cursor:
            continue
        out_parts.append(html.escape(text[cursor:s]))
        color = "#DBEAFE" if ent["entity_type"] == "Disease" else "#D1FAE5"
        fg = "#1E40AF" if ent["entity_type"] == "Disease" else "#065F46"
        out_parts.append(
            f"<span style='background:{color}; color:{fg}; padding:2px 6px; border-radius:6px; font-weight:600;'>"
            f"{html.escape(text[s:e])} <small>[{html.escape(ent['entity_type'])}]</small></span>"
        )
        cursor = e
    out_parts.append(html.escape(text[cursor:]))
    return f"<div class='hc-card' style='line-height:1.8;'>{''.join(out_parts)}</div>"


tab_analyze, tab_model, tab_eval = st.tabs([
    "🔬 Analyze & Compare (Task 16 vs Task 18)",
    "🧬 Model Information & Limitations",
    "📊 BC5CDR Evaluation Metrics",
])

with tab_analyze:
    st.markdown("#### Enter Health or Biomedical Text")
    text_in = st.text_area(
        "Medical description",
        key="tr_nlp_text",
        height=110,
        placeholder="Enter medical text...",
    )
    if st.button("🚀 Run PubMedBERT & Task 16 Comparison", type="primary", key="btn_tr_compare", width="stretch"):
        if not text_in or not text_in.strip():
            st.warning("Please enter non-empty text.")
        else:
            with st.spinner("Running PubMedBERT classification, BIO NER, and Task 16 contextual comparison..."):
                ok, _, cmp_res, err = api_post(
                    "/api/transformer-nlp/compare",
                    {"text": text_in, "user_id": user_id},
                    timeout=30,
                )
            if ok and isinstance(cmp_res, dict):
                st.session_state.tr_nlp_cmp = cmp_res
            else:
                st.error(err or "Transformer NLP analysis failed.")

    cmp_data = st.session_state.get("tr_nlp_cmp")
    if isinstance(cmp_data, dict):
        t18 = cmp_data["task_18_transformer"]
        t16 = cmp_data["task_16_rule_based"]
        cls_res = t18["classification"]
        ents = t18["ner_entities"]

        st.markdown("---")
        st.markdown("### 1. Transformer Output (PubMedBERT)")
        c1, c2, c3 = st.columns(3)
        c1.metric("Predicted Topic Class", cls_res["predicted_label"])
        c2.metric("Softmax Confidence", f"{cls_res['confidence']*100:.1f}%")
        c3.metric("PubMedBERT Latency", f"{t18['latency_ms']} ms")

        if cls_res.get("truncated"):
            st.warning(f"Input exceeded `max_length={cls_res['max_length']}` tokens and was truncated.")

        st.markdown("**Highlighted Biomedical Entities (BIO Span Reconstruction):**")
        st.markdown(_render_highlighted_entities(text_in, ents), unsafe_allow_html=True)

        if ents:
            st.dataframe(pd.DataFrame(ents), width="stretch", hide_index=True)
        else:
            st.info("No `Disease` or `Chemical` spans detected by PubMedBERT NER in this text.")

        if t18.get("review_required"):
            for fl in t18.get("contextual_flags", []):
                st.warning(fl)

        st.markdown("---")
        st.markdown("### 2. Task 16 Contextual Rule Output vs Task 18 Comparison")
        st.metric("Task 16 Rule-Based Latency", f"{t16['latency_ms']} ms")

        syms = t16.get("symptoms_extracted", [])
        if syms:
            st.dataframe(
                pd.DataFrame([
                    {
                        "Normalized Symptom": s["normalized_name"],
                        "Status (Negation/Temporal)": s["status"],
                        "Subject": s["subject"],
                        "Severity": s.get("severity") or "Not specified",
                    }
                    for s in syms
                ]),
                width="stretch",
                hide_index=True,
            )
        for note in cmp_data.get("comparison_notes", []):
            st.caption(f"• {note}")

with tab_model:
    ok_mi, mi, err_mi = api_get("/api/transformer-nlp/model-info", timeout=10)
    if ok_mi and isinstance(mi, dict):
        st.json(mi)
    else:
        st.error(err_mi or "Model info unavailable.")
    st.markdown(
        """
        **Known Limitations:**
        - Fine-tuned on `tner/bc5cdr` (`Disease` and `Chemical` spans), not clinical symptom-status corpora.
        - Surface entity recognition does not replace Task 16's scoped negation, resolved-symptom, or family-history rules.
        - CPU inference is bounded to `max_sequence_length=96`.
        """
    )

with tab_eval:
    ok_ev, ev, err_ev = api_get("/api/transformer-nlp/evaluation", timeout=10)
    if ok_ev and isinstance(ev, dict):
        ce = ev["classification_evaluation"]["test_metrics"]
        ne = ev["ner_evaluation"]["test_metrics"]
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Classifier Accuracy", f"{ce['accuracy']*100:.2f}%")
        k2.metric("Classifier Macro F1", f"{ce['macro_f1']*100:.2f}%")
        k3.metric("NER Entity F1 (seqeval)", f"{ne['entity_f1']*100:.2f}%")
        k4.metric("NER Entity Precision", f"{ne['entity_precision']*100:.2f}%")
        st.json(ev["training_config"])
    else:
        st.error(err_ev or "Evaluation metrics unavailable.")
