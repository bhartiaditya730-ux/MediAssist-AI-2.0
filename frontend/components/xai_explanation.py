"""
Reusable Streamlit Explainable AI (XAI) Section Component.
Integrates SHAP, LIME, global feature importance, and patient-friendly summaries.
"""

from typing import Any, Dict
import pandas as pd
import streamlit as st
from frontend.components.api_client import api_get, api_post
from frontend.components.style import COLORS
from frontend.components.xai_charts import (
    plot_global_shap_importance,
    plot_lime_local_chart,
    plot_shap_local_waterfall,
)

DEFAULT_SAMPLE_INPUTS: Dict[str, Dict[str, Any]] = {
    "diabetes_pima": {
        "Pregnancies": 2.0, "Glucose": 135.0, "BloodPressure": 72.0, "SkinThickness": 28.0,
        "Insulin": 110.0, "BMI": 31.2, "DiabetesPedigreeFunction": 0.45, "Age": 38.0,
    },
    "heart_disease": {
        "age": 54.0, "sex": 1.0, "cp": 3.0, "trestbps": 135.0, "chol": 240.0,
        "fbs": 0.0, "restecg": 1.0, "thalach": 145.0, "exang": 0.0, "oldpeak": 1.2,
        "slope": 2.0, "ca": 0.0, "thal": 3.0,
    },
    "heart_disease_cleveland": {
        "age": 54.0, "sex": 1.0, "cp": 3.0, "trestbps": 135.0, "chol": 240.0,
        "fbs": 0.0, "restecg": 1.0, "thalach": 145.0, "exang": 0.0, "oldpeak": 1.2,
        "slope": 2.0, "ca": 0.0, "thal": 3.0,
    },
    "liver_disease": {
        "age": 45.0, "gender": "Male", "tot_bilirubin": 1.2, "direct_bilirubin": 0.4,
        "alkphos": 210.0, "sgpt": 35.0, "sgot": 40.0, "tot_proteins": 6.8,
        "albumin": 3.4, "ag_ratio": 1.0,
    },
    "kidney_disease": {
        "Bp": 80.0, "Sg": 1.015, "Al": 1.0, "Su": 0.0, "Rbc": 1.0, "Bu": 38.0,
        "Sc": 1.3, "Sod": 138.0, "Pot": 4.4, "Hemo": 12.8, "Wbcc": 7800.0,
        "Rbcc": 4.6, "Htn": 1.0,
    },
    "nhanes_cardiometabolic": {
        "RIDAGEYR": 52.0, "gender": "Male", "BMXBMI": 29.4, "BMXWAIST": 99.0,
        "BPXSY1": 132.0, "BPXDI1": 82.0, "LBXTC": 205.0, "LBDHDD": 44.0,
    },
}


def render_xai_explain_section(user_id: int) -> None:
    """Render the Explain Prediction (SHAP & LIME) interface inside ML Model Comparison."""
    st.markdown("### Explain Prediction (SHAP & LIME)")
    st.caption(
        "Inspect local feature contributions (SHAP & LIME), global feature importance, and plain-language "
        "summaries for the six active production models without altering predictions or production artifacts."
    )

    ok_sm, sm_data, err_sm = api_get("/api/xai/supported-models", timeout=10)
    if not ok_sm or not isinstance(sm_data, dict):
        st.error(err_sm or "Could not load XAI model compatibility metadata.")
        return

    all_models = sm_data.get("models", [])
    supported = [m for m in all_models if m.get("xai_supported")]
    unsupported = [m for m in all_models if not m.get("xai_supported")]

    if not supported:
        st.warning("No XAI-supported models are currently available.")
        return

    sel_mid = st.selectbox(
        "1. Select Production Model to Explain",
        options=[m["model_id"] for m in supported],
        format_func=lambda mid: next(
            (f"{m['title']} ({m['model_name']} — SHAP: {m['shap_explainer']}, LIME: Yes)" for m in supported if m["model_id"] == mid),
            mid,
        ),
        key="xai_model_sel",
    )
    cur_meta = next(m for m in supported if m["model_id"] == sel_mid)

    if unsupported:
        with st.expander("ℹ️ Models Currently Unavailable for Tabular XAI", expanded=False):
            for um in unsupported:
                st.write(f"- **{um['title']}** (`{um['model_id']}`): {um.get('unavailable_reason')}")

    c_m1, c_m2 = st.columns(2)
    with c_m1:
        exp_method = st.selectbox(
            "2. Explanation Method",
            options=["both", "shap", "lime"],
            format_func=lambda x: {"both": "Both SHAP & LIME", "shap": "SHAP Only", "lime": "LIME Only"}[x],
            key="xai_method_sel",
        )
    with c_m2:
        req_class = st.selectbox(
            "3. Class to Explain",
            options=[1, 0],
            format_func=lambda c: cur_meta["class_labels"][c] if c < len(cur_meta["class_labels"]) else str(c),
            key="xai_class_sel",
        )

    st.markdown("#### 4. Clinical Input Parameters")
    defaults = DEFAULT_SAMPLE_INPUTS.get(sel_mid, {})
    feat_names = cur_meta.get("feature_names", [])
    input_vals: Dict[str, Any] = {}
    cols = st.columns(4)
    for idx, fname in enumerate(feat_names):
        with cols[idx % 4]:
            dval = defaults.get(fname, 0.0)
            if isinstance(dval, str):
                input_vals[fname] = st.selectbox(
                    fname,
                    options=["Male", "Female"],
                    index=0 if dval == "Male" else 1,
                    key=f"xai_in_{sel_mid}_{fname}",
                )
            else:
                input_vals[fname] = st.number_input(
                    fname,
                    value=float(dval),
                    format="%.3f" if abs(float(dval)) < 10 else "%.2f",
                    key=f"xai_in_{sel_mid}_{fname}",
                )

    c_b1, c_b2 = st.columns(2)
    with c_b1:
        if st.button("🔍 Generate Local Explanation", type="primary", key="btn_xai_explain", width="stretch"):
            with st.spinner("Computing SHAP / LIME local explanation on unmodified production model..."):
                ok_ex, _, ex_res, err_ex = api_post(
                    "/api/xai/explain",
                    {
                        "model_id": sel_mid,
                        "features": input_vals,
                        "explanation_method": exp_method,
                        "requested_class": req_class,
                    },
                    timeout=45,
                )
            if ok_ex and isinstance(ex_res, dict):
                st.session_state["xai_latest_result"] = ex_res
            else:
                st.error(err_ex or "Explanation generation failed.")

    with c_b2:
        if st.button("📊 Load Global Feature Importance (SHAP)", key="btn_xai_global", width="stretch"):
            with st.spinner("Loading global mean(|SHAP|) feature importance..."):
                ok_gl, gl_res, err_gl = api_get(f"/api/xai/feature-importance/{sel_mid}", timeout=45)
            if ok_gl and isinstance(gl_res, dict):
                st.session_state["xai_global_result"] = gl_res
            else:
                st.error(err_gl or "Global feature importance unavailable.")

    ex_res = st.session_state.get("xai_latest_result")
    if isinstance(ex_res, dict) and ex_res.get("model_id") == sel_mid:
        st.markdown("---")
        pred = ex_res["prediction"]
        summ = ex_res["patient_friendly_summary"]

        st.markdown(
            f"""
            <div class="hc-card" style="background-color:{COLORS['light_blue']}; border-color:#BFDBFE;">
                <strong>🧠 Unmodified Production Prediction: {pred['predicted_label']}</strong>
                <p style="margin:0.4rem 0 0 0; color:{COLORS['text_primary']};">{summ['summary_text']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.warning(summ["disclaimer"])

        shap_res = ex_res.get("shap")
        lime_res = ex_res.get("lime")

        if shap_res:
            plot_shap_local_waterfall(shap_res)
            st.caption(
                f"SHAP Explainer: `{shap_res['explainer_name']}` | Output Space: `{shap_res['output_space']}` | "
                f"Base Value: `{shap_res['base_value']}` | Additive Check Diff: `{shap_res['additive_consistency_diff']}` | "
                f"Time: `{shap_res['execution_time_sec']}s`"
            )

        if lime_res:
            plot_lime_local_chart(lime_res)
            st.caption(
                f"LIME Local Fidelity (R²): `{lime_res.get('local_fidelity_r2')}` | "
                f"Perturbation Samples: `{lime_res.get('num_samples')}` | Seed: `{lime_res.get('random_state')}` | "
                f"Time: `{lime_res.get('execution_time_sec')}s`"
            )

    gl_res = st.session_state.get("xai_global_result")
    if isinstance(gl_res, dict) and gl_res.get("model_id") == sel_mid:
        st.markdown("---")
        plot_global_shap_importance(gl_res)
        st.dataframe(pd.DataFrame(gl_res.get("global_importance", [])), width="stretch", hide_index=True)
