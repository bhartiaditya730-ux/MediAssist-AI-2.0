"""
Advanced Blood Cell Image Classification & Grad-CAM Page (Task 19).
Supports Existing MLP Baseline, PyTorch Custom CNN, ResNet18, and EfficientNet-B0
with Grad-CAM visual explanations and untouched test-set model comparison.
"""

import base64
import io
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from PIL import Image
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
    page_title="Blood Cell CNN & Grad-CAM | MediAssist AI",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="adv_blood_cell")

render_page_header(
    title="Advanced Blood Cell Classification (CNN, Transfer Learning & Grad-CAM)",
    subtitle="Compare PyTorch Custom CNN, ResNet18, and EfficientNet-B0 against the 8-class MLP baseline with Grad-CAM visual attribution.",
    badge_text="Candidate Isolated",
    badge_tone="blue",
)

st.info(
    "Academic Research Prototype: This blood-cell image classification module is for educational and research "
    "purposes only. It is not a cancer diagnosis system or a clinically validated diagnostic tool."
)

if not st.session_state.get("user_id"):
    st.error("Please sign in first to use Advanced Blood Cell Image Classification.")
    safe_page_link("pages/login.py", label="Sign In to Continue", icon="🔑")
    st.stop()

user_id = st.session_state.user_id

ok_m, m_data, err_m = api_get("/api/blood-cell-advanced/models", timeout=10)
if not ok_m or not isinstance(m_data, dict):
    st.error(err_m or "Could not load blood cell model catalog.")
    st.stop()

models_list = [m for m in m_data.get("models", []) if m.get("available")]
if not models_list:
    st.warning("No blood cell models are currently trained or available.")
    st.stop()

# ==============================================================================
# SECTION A & B: IMAGE UPLOAD & MODEL SELECTION
# ==============================================================================
col_up, col_cfg = st.columns([1.2, 1.4])
with col_up:
    st.markdown("### Section A – Image Upload")
    st.caption("Supported formats: JPG, JPEG, PNG, BMP (max 5 MB). Upload a clear microscopy crop to analyze or replace the current image.")
    uploaded = st.file_uploader(
        "Upload a blood-cell microscopy image (.jpg, .jpeg, .png, .bmp)",
        type=["jpg", "jpeg", "png", "bmp"],
        key="adv_bc_uploader",
    )
    if uploaded is not None:
        st.image(uploaded, caption=f"Uploaded: {uploaded.name} ({round(uploaded.size / 1024, 1)} KB)", width=240)

with col_cfg:
    st.markdown("### Section B – Model Selection")
    sel_mid = st.selectbox(
        "Select Classification Model",
        options=[m["model_id"] for m in models_list],
        format_func=lambda mid: next((m["title"] for m in models_list if m["model_id"] == mid), mid),
        key="adv_bc_model_sel",
    )
    cur_m = next(m for m in models_list if m["model_id"] == sel_mid)
    st.caption(
        f"Grad-CAM Support: **{'Available' if cur_m.get('gradcam_supported') else 'Not applicable (non-spatial MLP)'}**"
    )

    c_b1, c_b2 = st.columns(2)
    with c_b1:
        pred_clicked = st.button("🚀 Classify Blood Cell", type="primary", key="btn_adv_bc_predict", width="stretch")
    with c_b2:
        gcam_clicked = st.button(
            "🔥 Generate Grad-CAM",
            key="btn_adv_bc_gradcam",
            disabled=not cur_m.get("gradcam_supported"),
            width="stretch",
        )

if pred_clicked or gcam_clicked:
    if uploaded is None:
        st.warning("Please upload a blood-cell image first.")
    else:
        raw_bytes = uploaded.getvalue()
        b64_img = base64.b64encode(raw_bytes).decode("ascii")
        if pred_clicked:
            with st.spinner("Running blood-cell classification..."):
                ok_p, _, p_res, err_p = api_post(
                    "/api/blood-cell-advanced/predict",
                    {"user_id": user_id, "model_id": sel_mid, "filename": uploaded.name, "image_base64": b64_img},
                    timeout=30,
                )
            if ok_p and isinstance(p_res, dict):
                st.session_state["adv_bc_pred"] = p_res
            else:
                st.error(err_p or "Prediction failed.")

        if gcam_clicked:
            with st.spinner("Computing Grad-CAM class activation heatmap..."):
                ok_g, _, g_res, err_g = api_post(
                    "/api/blood-cell-advanced/gradcam",
                    {"user_id": user_id, "model_id": sel_mid, "filename": uploaded.name, "image_base64": b64_img},
                    timeout=30,
                )
            if ok_g and isinstance(g_res, dict):
                st.session_state["adv_bc_gradcam"] = g_res
            else:
                st.error(err_g or "Grad-CAM generation failed.")

# ==============================================================================
# SECTION C: PREDICTION RESULTS
# ==============================================================================
pred_res = st.session_state.get("adv_bc_pred")
if isinstance(pred_res, dict):
    st.markdown("---")
    st.markdown("### Section C – Prediction")
    k1, k2, k3 = st.columns(3)
    k1.metric("Predicted Class", pred_res["predicted_class"].upper())
    k2.metric("Confidence", f"{pred_res['confidence']*100:.2f}%")
    k3.metric("Model", pred_res.get("model_name", pred_res.get("model_id", "")))

    probs = pred_res.get("probabilities", {})
    if probs:
        df_prob = pd.DataFrame([{"Class": k, "Probability": v} for k, v in probs.items()]).sort_values(
            "Probability", ascending=True
        )
        fig = go.Figure(
            go.Bar(
                x=df_prob["Probability"],
                y=df_prob["Class"],
                orientation="h",
                marker_color=COLORS["primary"],
                text=[f"{v*100:.1f}%" for v in df_prob["Probability"]],
                textposition="outside",
            )
        )
        fig.update_layout(
            title="8-Class Probability Distribution",
            xaxis=dict(range=[0, 1.1]),
            template="plotly_white",
            height=300,
            margin=dict(l=20, r=30, t=40, b=30),
        )
        st.plotly_chart(fig, width="stretch")

# ==============================================================================
# SECTION D: GRAD-CAM VISUALIZATION
# ==============================================================================
gcam_res = st.session_state.get("adv_bc_gradcam")
if isinstance(gcam_res, dict):
    st.markdown("---")
    st.markdown("### Section D – Grad-CAM Visual Explanation")
    st.caption(
        f"Explained Class: **{gcam_res['explained_class']}** (Confidence: {gcam_res['confidence']*100:.2f}%) | "
        f"Target Layer: `{gcam_res['target_layer']}`"
    )
    g1, g2, g3 = st.columns(3)
    with g1:
        st.image(Image.open(io.BytesIO(base64.b64decode(gcam_res["original_base64"]))), caption="Original Image", width=220)
    with g2:
        st.image(Image.open(io.BytesIO(base64.b64decode(gcam_res["heatmap_base64"]))), caption="Grad-CAM Heatmap", width=220)
    with g3:
        st.image(Image.open(io.BytesIO(base64.b64decode(gcam_res["overlay_base64"]))), caption="Heatmap Overlay", width=220)
    st.warning(gcam_res.get("explanation_note", ""))

# ==============================================================================
# SECTION E: MODEL COMPARISON TABLE
# ==============================================================================
st.markdown("---")
st.markdown("### Section E – Untouched Test-Set Model Comparison (n = 2,562)")
ok_c, cmp_data, _ = api_get("/api/blood-cell-advanced/comparison", timeout=10)
if ok_c and isinstance(cmp_data, dict) and cmp_data.get("comparison"):
    st.dataframe(pd.DataFrame(cmp_data["comparison"]), width="stretch", hide_index=True)
else:
    st.info("Comparison metrics will appear once advanced model training completes.")

with st.expander("🧪 Task 29 — Experimental 6-Class Blood Cell Candidate (Excludes IG & Neutrophil)", expanded=False):
    st.caption(
        "Isolated experimental ResNet18 6-class model (`basophil`, `eosinophil`, `erythroblast`, "
        "`lymphocyte`, `monocyte`, `platelet`). The 8-class pipeline above remains primary."
    )
    if st.button("🔬 Run Experimental 6-Class Inference", key="btn_exp_6class_predict"):
        if uploaded is None:
            st.warning("Please upload a blood-cell image in Section A first.")
        else:
            b64_img = base64.b64encode(uploaded.getvalue()).decode("ascii")
            with st.spinner("Running isolated 6-class experimental inference..."):
                ok_6, _, res_6, err_6 = api_post(
                    "/api/blood-cell-advanced/experimental-6class/predict",
                    {"user_id": user_id, "filename": uploaded.name, "image_base64": b64_img},
                    timeout=30,
                )
            if ok_6 and isinstance(res_6, dict):
                c1, c2 = st.columns(2)
                c1.metric("6-Class Prediction (Experimental)", str(res_6.get("predicted_class", "")).upper())
                c2.metric("Confidence", f"{float(res_6.get('confidence', 0.0)) * 100:.2f}%")
                st.caption(res_6.get("disclaimer", ""))
            else:
                st.error(err_6 or "Experimental 6-class inference failed.")
