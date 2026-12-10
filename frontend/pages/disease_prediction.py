"""
Disease Prediction & Clinical Screening Module
Modern Medical AI Interface preserving exact Scikit-Learn feature contracts and FastAPI endpoints.
"""

from typing import Any, Dict
import streamlit as st
from frontend.components import (
    inject_global_css,
    render_sidebar,
    safe_page_link,
    render_page_header,
    render_prediction_result_card,
    api_get,
    api_post,
    get_models_status,
    COLORS,
)

st.set_page_config(
    page_title="Disease Prediction | MediAssist AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="prediction")

backend_ok, models_data = get_models_status()
active_cnt = sum(1 for v in models_data.values() if v.get("loaded"))

render_page_header(
    title="AI Health Screening & Disease Prediction",
    subtitle="Validated Scikit-Learn clinical screening pipelines. Educational decision-support only.",
    badge_text=f"🟢 {active_cnt} Active Models" if backend_ok else "🔴 Backend Offline",
    badge_tone="green" if backend_ok else "red",
)

if not st.session_state.get("user_id"):
    st.error("Please sign in first to run disease risk screenings and save results to your history.")
    safe_page_link("pages/login.py", label="Sign In to Continue", icon="🔑")
    st.stop()

user_id = st.session_state.get("user_id")


def render_model_eval_banner(model_key: str, description: str, caveat: str = "") -> None:
    """Display verified evaluation metrics from /api/prediction/models for a module."""
    meta = models_data.get(model_key, {})
    m_name = meta.get("model_name", "Validated Pipeline")
    m_ver = meta.get("version", "N/A")
    tm = meta.get("best_test_metrics", {})

    metrics_parts = []
    if tm.get("accuracy") is not None:
        metrics_parts.append(f"Test Acc: **{tm['accuracy']*100:.1f}%**")
    if tm.get("f1_score") is not None:
        metrics_parts.append(f"F1: **{tm['f1_score']*100:.1f}%**")
    if tm.get("roc_auc") is not None:
        metrics_parts.append(f"ROC-AUC: **{tm['roc_auc']:.3f}**")
    metrics_str = " | ".join(metrics_parts) if metrics_parts else "Metrics loaded from registry"

    st.markdown(
        f"""
        <div class="hc-card" style="background-color:{COLORS['light_blue']}; border-color:#BFDBFE;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <strong style="color:{COLORS['dark_blue']};">{meta.get('title', model_key)} — {m_name} (v{m_ver})</strong>
                <span class="hc-badge hc-badge-green">VALIDATED</span>
            </div>
            <p style="font-size:0.86rem; color:{COLORS['text_primary']}; margin:0.4rem 0 0.25rem 0;">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"Verified Evaluation: {metrics_str}")
    if caveat:
        st.warning(caveat)


def submit_prediction(prediction_type: str, features: Dict[str, Any], model_choice: str = "combined") -> None:
    """Submit prediction payload to FastAPI /api/prediction/predict and render result card."""
    payload = {
        "user_id": user_id,
        "prediction_type": prediction_type,
        "model_choice": model_choice,
        "features": features,
    }
    with st.spinner("Running validated Scikit-Learn pipeline..."):
        ok, status_code, data, err_msg = api_post("/api/prediction/predict", payload, timeout=12)

    if ok and isinstance(data, dict):
        render_prediction_result_card(data)
    elif status_code == 503:
        st.warning(f"Unavailable / Pending: {err_msg}")
    else:
        st.error(f"Validation or Server Error ({status_code}): {err_msg}")


tab_heart, tab_pima, tab_liver, tab_kidney, tab_nhanes, tab_pending, tab_history = st.tabs([
    "❤️ Heart Disease",
    "🩸 Diabetes (PIMA)",
    "🧪 Liver Disease",
    "🫘 Kidney Disease",
    "📊 NHANES Cardiometabolic",
    "🚧 Pending Modules",
    "📜 Prediction History",
])

# ==============================================================================
# TAB 1: HEART DISEASE (Combined & Cleveland)
# ==============================================================================
with tab_heart:
    heart_cohort = st.radio(
        "Select Validated Cohort Model",
        ["Combined Multi-Cohort (918 unique patients)", "Cleveland Cohort (303 patients)"],
        horizontal=True,
        key="heart_cohort_radio",
    )
    selected_heart_key = "heart_disease_cleveland" if "Cleveland" in heart_cohort else "heart_disease"
    render_model_eval_banner(
        selected_heart_key,
        "Evaluates 13 cardiovascular clinical and exercise-ECG parameters using a Calibrated SVM (RBF) pipeline.",
    )

    with st.form("heart_disease_form"):
        st.markdown("#### 1. Demographics & Resting Vitals")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            h_age = st.number_input("Age (years)", min_value=18, max_value=110, value=54, help="Patient age in years (18–110).")
        with c2:
            h_sex = st.selectbox("Sex", ["Male", "Female"], help="Biological sex.")
        with c3:
            h_trestbps = st.number_input("Resting BP (mmHg)", min_value=60, max_value=260, value=130, help="Resting systolic blood pressure in mmHg.")
        with c4:
            h_chol = st.number_input("Serum Cholesterol (mg/dL)", min_value=80, max_value=700, value=230, help="Total serum cholesterol in mg/dL.")

        st.markdown("#### 2. Symptoms & Blood Sugar / ECG")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            h_cp = st.selectbox("Chest Pain Type (cp)", [1, 2, 3, 4], index=2, help="1: Typical Angina, 2: Atypical Angina, 3: Non-anginal Pain, 4: Asymptomatic.")
        with c2:
            h_fbs = st.selectbox("Fasting Sugar > 120 mg/dL (fbs)", [0, 1], help="1 = True (>120 mg/dL), 0 = False.")
        with c3:
            h_restecg = st.selectbox("Resting ECG (restecg)", [0, 1, 2], help="0: Normal, 1: ST-T abnormality, 2: LV hypertrophy.")
        with c4:
            h_thalach = st.number_input("Max Heart Rate (thalach)", min_value=50, max_value=230, value=150, help="Maximum heart rate achieved during exercise.")

        st.markdown("#### 3. Exercise Stress & Vessel Indicators")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            h_exang = st.selectbox("Exercise Angina (exang)", [0, 1], help="1 = Yes, 0 = No.")
        with c2:
            h_oldpeak = st.number_input("ST Depression (oldpeak)", min_value=-3.0, max_value=10.0, value=1.0, step=0.1, help="Exercise-induced ST depression relative to rest.")
        with c3:
            h_slope = st.selectbox("ST Slope (slope)", [1, 2, 3], index=1, help="1: Upsloping, 2: Flat, 3: Downsloping.")
        with c4:
            h_ca = st.selectbox("Major Vessels (ca)", [0, 1, 2, 3], help="Number of major vessels colored by fluoroscopy (0–3).")

        h_thal = st.selectbox("Thalassemia (thal)", [3, 6, 7], help="3: Normal, 6: Fixed defect, 7: Reversible defect.")
        submitted_heart = st.form_submit_button("Run Heart Disease Screening", type="primary", width="stretch")

    if submitted_heart:
        submit_prediction(
            "heart_disease",
            {
                "age": h_age, "sex": h_sex, "cp": h_cp, "trestbps": h_trestbps,
                "chol": h_chol, "fbs": h_fbs, "restecg": h_restecg, "thalach": h_thalach,
                "exang": h_exang, "oldpeak": h_oldpeak, "slope": h_slope, "ca": h_ca, "thal": h_thal,
            },
            model_choice="cleveland" if "Cleveland" in heart_cohort else "combined",
        )

# ==============================================================================
# TAB 2: PIMA DIABETES
# ==============================================================================
with tab_pima:
    render_model_eval_banner(
        "diabetes_pima",
        "Leakage-free Logistic Regression pipeline trained on 768 PIMA records (biological zeros masked and median-imputed strictly inside training folds).",
    )

    with st.form("pima_diabetes_form"):
        st.markdown("#### 1. Metabolic & Blood Glucose Measurements")
        c1, c2, c3 = st.columns(3)
        with c1:
            p_gluc = st.number_input("Plasma Glucose (mg/dL)", min_value=30.0, max_value=500.0, value=120.0, help="2-hour oral glucose tolerance test plasma glucose.")
        with c2:
            p_ins = st.number_input("2-Hour Serum Insulin (mu U/ml)", min_value=1.0, max_value=900.0, value=95.0, help="2-hour serum insulin concentration.")
        with c3:
            p_dpf = st.number_input("Diabetes Pedigree Function", min_value=0.01, max_value=3.0, value=0.45, step=0.01, help="Genetic/family diabetes likelihood score.")

        st.markdown("#### 2. Anthropometrics & Patient History")
        c1, c2, c3 = st.columns(3)
        with c1:
            p_age = st.number_input("Age (years)", min_value=18, max_value=110, value=35)
        with c2:
            p_preg = st.number_input("Pregnancies", min_value=0, max_value=25, value=1)
        with c3:
            p_bmi = st.number_input("BMI (kg/m²)", min_value=10.0, max_value=80.0, value=29.0, step=0.1)

        c4, c5 = st.columns(2)
        with c4:
            p_bp = st.number_input("Diastolic BP (mmHg)", min_value=30.0, max_value=250.0, value=72.0)
        with c5:
            p_skin = st.number_input("Skin Thickness (mm)", min_value=1.0, max_value=100.0, value=23.0, help="Triceps skin fold thickness.")

        submitted_pima = st.form_submit_button("Run PIMA Diabetes Screening", type="primary", width="stretch")

    if submitted_pima:
        submit_prediction(
            "diabetes",
            {
                "Pregnancies": p_preg, "Glucose": p_gluc, "BloodPressure": p_bp,
                "SkinThickness": p_skin, "Insulin": p_ins, "BMI": p_bmi,
                "DiabetesPedigreeFunction": p_dpf, "Age": p_age,
            },
        )

# ==============================================================================
# TAB 3: LIVER DISEASE (ILPD)
# ==============================================================================
with tab_liver:
    render_model_eval_banner(
        "liver_disease",
        "Balanced Random Forest classifier trained on 570 deduplicated ILPD records with verified biochemistry column alignment.",
    )

    with st.form("liver_disease_form"):
        st.markdown("#### 1. Patient Demographics")
        c1, c2 = st.columns(2)
        with c1:
            l_age = st.number_input("Age (years)", min_value=1, max_value=110, value=45)
        with c2:
            l_gender = st.selectbox("Gender", ["Male", "Female"])

        st.markdown("#### 2. Bilirubin & Liver Enzymes")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            l_tb = st.number_input("Total Bilirubin (mg/dL)", min_value=0.1, max_value=80.0, value=1.0, step=0.1)
        with c2:
            l_db = st.number_input("Direct Bilirubin (mg/dL)", min_value=0.0, max_value=30.0, value=0.3, step=0.1)
        with c3:
            l_alp = st.number_input("Alkaline Phosphatase (U/L)", min_value=20.0, max_value=2500.0, value=200.0)
        with c4:
            l_sgpt = st.number_input("SGPT / ALT (U/L)", min_value=5.0, max_value=2500.0, value=35.0)

        st.markdown("#### 3. Transaminase & Protein Panel")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            l_sgot = st.number_input("SGOT / AST (U/L)", min_value=5.0, max_value=5000.0, value=40.0)
        with c2:
            l_tp = st.number_input("Total Proteins (g/dL)", min_value=2.0, max_value=12.0, value=6.6, step=0.1)
        with c3:
            l_alb = st.number_input("Albumin (g/dL)", min_value=0.5, max_value=7.0, value=3.2, step=0.1)
        with c4:
            l_ag = st.number_input("Albumin/Globulin Ratio", min_value=0.1, max_value=4.0, value=0.95, step=0.05)

        submitted_liver = st.form_submit_button("Run Liver Disease Screening", type="primary", width="stretch")

    if submitted_liver:
        if l_db > l_tb:
            st.error("Validation Error: Direct Bilirubin cannot exceed Total Bilirubin.")
        else:
            submit_prediction(
                "liver_disease",
                {
                    "age": l_age, "gender": l_gender, "tot_bilirubin": l_tb,
                    "direct_bilirubin": l_db, "alkphos": l_alp, "sgpt": l_sgpt,
                    "sgot": l_sgot, "tot_proteins": l_tp, "albumin": l_alb, "ag_ratio": l_ag,
                },
            )

# ==============================================================================
# TAB 4: CHRONIC KIDNEY DISEASE (CKD)
# ==============================================================================
with tab_kidney:
    render_model_eval_banner(
        "kidney_disease",
        "Calibrated SVM (RBF) pipeline across 13 renal, urine, and hematology indicators.",
        caveat="Dataset Limitation: Trained on `new_model.csv` (400 records), which was pre-imputed with global means prior to publication. Treat high accuracy strictly as an academic demonstration.",
    )

    with st.form("kidney_disease_form"):
        st.markdown("#### 1. Blood Pressure & Urine Analysis")
        c1, c2, c3 = st.columns(3)
        with c1:
            k_bp = st.number_input("Blood Pressure (mmHg)", min_value=40.0, max_value=220.0, value=80.0)
        with c2:
            k_sg = st.selectbox("Specific Gravity (Sg)", [1.005, 1.010, 1.015, 1.020, 1.025], index=3)
        with c3:
            k_al = st.selectbox("Urine Albumin (Al)", [0, 1, 2, 3, 4, 5])

        c4, c5 = st.columns(2)
        with c4:
            k_su = st.selectbox("Urine Sugar (Su)", [0, 1, 2, 3, 4, 5])
        with c5:
            k_rbc = st.selectbox("Urine RBC (1=Normal, 0=Abnormal)", [1, 0])

        st.markdown("#### 2. Renal Biochemistry")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            k_bu = st.number_input("Blood Urea (mg/dL)", min_value=1.0, max_value=450.0, value=36.0)
        with c2:
            k_sc = st.number_input("Serum Creatinine (mg/dL)", min_value=0.1, max_value=80.0, value=1.1, step=0.1)
        with c3:
            k_sod = st.number_input("Sodium (mEq/L)", min_value=90.0, max_value=180.0, value=138.0)
        with c4:
            k_pot = st.number_input("Potassium (mEq/L)", min_value=1.5, max_value=12.0, value=4.5, step=0.1)

        st.markdown("#### 3. Hematology & Clinical Status")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            k_hemo = st.number_input("Hemoglobin (g/dL)", min_value=2.0, max_value=20.0, value=14.0, step=0.1)
        with c2:
            k_wbcc = st.number_input("WBC Count (cells/cumm)", min_value=1000.0, max_value=35000.0, value=7800.0, step=100.0)
        with c3:
            k_rbcc = st.number_input("RBC Count (millions/cmm)", min_value=1.5, max_value=9.0, value=5.0, step=0.1)
        with c4:
            k_htn = st.selectbox("Hypertension (0=No, 1=Yes)", [0, 1])

        submitted_kidney = st.form_submit_button("Run Kidney Disease Screening", type="primary", width="stretch")

    if submitted_kidney:
        submit_prediction(
            "kidney_disease",
            {
                "Bp": k_bp, "Sg": k_sg, "Al": k_al, "Su": k_su, "Rbc": k_rbc,
                "Bu": k_bu, "Sc": k_sc, "Sod": k_sod, "Pot": k_pot,
                "Hemo": k_hemo, "Wbcc": k_wbcc, "Rbcc": k_rbcc, "Htn": k_htn,
            },
        )

# ==============================================================================
# TAB 5: NHANES 2013-2014 CARDIOMETABOLIC
# ==============================================================================
with tab_nhanes:
    render_model_eval_banner(
        "nhanes_cardiometabolic",
        "Trained on 5,581 NHANES Cycle 8 adults (age >= 20) joined via SEQN across Demographic, Examination, Labs, and Questionnaire components (medications excluded to prevent target leakage).",
    )

    with st.form("nhanes_form"):
        st.markdown("#### 1. Demographics & Body Measures")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            n_age = st.number_input("Age (RIDAGEYR, years)", min_value=20, max_value=110, value=45)
        with c2:
            n_gender = st.selectbox("Gender", ["Male", "Female"])
        with c3:
            n_bmi = st.number_input("BMI (BMXBMI, kg/m²)", min_value=10.0, max_value=80.0, value=28.0, step=0.1)
        with c4:
            n_waist = st.number_input("Waist Circumference (cm)", min_value=40.0, max_value=200.0, value=95.0, step=0.5)

        st.markdown("#### 2. Blood Pressure & Lipid Panel")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            n_sbp = st.number_input("Systolic BP (BPXSY1, mmHg)", min_value=60.0, max_value=260.0, value=125.0)
        with c2:
            n_dbp = st.number_input("Diastolic BP (BPXDI1, mmHg)", min_value=30.0, max_value=160.0, value=78.0)
        with c3:
            n_tc = st.number_input("Total Cholesterol (mg/dL)", min_value=50.0, max_value=600.0, value=195.0)
        with c4:
            n_hdl = st.number_input("HDL Cholesterol (mg/dL)", min_value=10.0, max_value=150.0, value=52.0)

        submitted_nhanes = st.form_submit_button("Run NHANES Cardiometabolic Screening", type="primary", width="stretch")

    if submitted_nhanes:
        if n_dbp >= n_sbp:
            st.error("Validation Error: Diastolic BP should be lower than Systolic BP.")
        else:
            submit_prediction(
                "nhanes_cardiometabolic",
                {
                    "RIDAGEYR": n_age, "gender": n_gender, "BMXBMI": n_bmi, "BMXWAIST": n_waist,
                    "BPXSY1": n_sbp, "BPXDI1": n_dbp, "LBXTC": n_tc, "LBDHDD": n_hdl,
                },
            )

# ==============================================================================
# TAB 6: PENDING MODULES (NOT OPERATIONAL)
# ==============================================================================
with tab_pending:
    st.markdown("### Modules Pending Companion Datasets")
    st.caption("These modules are intentionally disabled and will not run until verified datasets are supplied.")

    p1, p2 = st.columns(2)
    with p1:
        st.markdown(
            f"""
            <div class="hc-card">
                <span class="hc-badge hc-badge-amber">PENDING DATASET</span>
                <h4 style="margin:0.6rem 0 0.35rem 0;">⚖️ Obesity Level Classification</h4>
                <p style="font-size:0.87rem; color:{COLORS['text_secondary']};">
                    Reference notebook <code>obesity-level-classification-with-99-accuracy.ipynb</code> is archived,
                    but <code>ObesityDataSet_raw_and_data_sinthetic.csv</code> was not present in incoming data or <code>Datasets_1.zip</code>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p2:
        st.markdown(
            f"""
            <div class="hc-card">
                <span class="hc-badge hc-badge-amber">PENDING DATASET</span>
                <h4 style="margin:0.6rem 0 0.35rem 0;">🔬 Blood Cell Cancer Detection</h4>
                <p style="font-size:0.87rem; color:{COLORS['text_secondary']};">
                    Reference notebook <code>blood-cell-cancer-detection.ipynb</code> is archived,
                    but the <code>bloodcells_dataset/</code> image directory was not present in incoming data or <code>Datasets_1.zip</code>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==============================================================================
# TAB 7: PREDICTION HISTORY
# ==============================================================================
with tab_history:
    c_title, c_btn = st.columns([4, 1])
    with c_title:
        st.markdown("### Patient Prediction History")
    with c_btn:
        if st.button("🔄 Refresh", width="stretch", key="pred_hist_refresh"):
            st.rerun()

    ok_h, records, err_h = api_get(f"/api/prediction/history/{user_id}", timeout=10)
    if ok_h and isinstance(records, list):
        if records:
            st.success(f"Found {len(records)} recorded screening(s).")
            for item in records:
                conf = float(item.get("confidence", 0.0))
                with st.expander(f"📋 {item.get('predicted_disease')} — {item.get('created_at')} ({conf:.1f}%)"):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"**Interpretation:** {item.get('risk_info', 'N/A')}")
                        if item.get("symptoms"):
                            st.markdown(f"**Submitted Features:** {', '.join(item['symptoms'])}")
                        if item.get("model_version"):
                            st.caption(f"Model: {item.get('model_version')}")
                    with col2:
                        st.metric("Probability", f"{conf:.1f}%")
                        st.caption(f"Record #{item.get('history_id')}")
        else:
            st.info("No prediction history yet. Run any active screening module above.")
    else:
        st.error(err_h or "Could not fetch prediction history.")
