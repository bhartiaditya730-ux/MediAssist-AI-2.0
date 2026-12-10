"""
Advanced ML Model Comparison & Analytics Page
Allows authorized users to run fair, leak-free ML experiments, compare candidate
algorithms with Plotly visualizations, and track experiment history in MySQL
without overwriting production models.
"""

import pandas as pd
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
from frontend.components.dnn_charts import (
    plot_dnn_accuracy_curves,
    plot_dnn_baseline_comparison,
    plot_dnn_confusion_matrix,
    plot_dnn_loss_curves,
)
from frontend.components.xai_explanation import render_xai_explain_section
from frontend.components.ml_comparison_charts import (
    plot_calibration_curves,
    plot_confusion_matrices,
    plot_cv_folds_line,
    plot_cv_variability,
    plot_learning_curve,
    plot_performance_bar,
    plot_permutation_importance,
    plot_pr_comparison,
    plot_roc_comparison,
    plot_threshold_analysis,
    plot_train_vs_test_gap,
    render_comparison_table,
)

st.set_page_config(
    page_title="ML Model Comparison | MediAssist AI",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_sidebar(active_page="ml_comparison")

render_page_header(
    title="ML Model Comparison & Experiment Analytics",
    subtitle="Fair stratified evaluation, cross-validation, hyperparameter tuning, and MySQL experiment tracking.",
    badge_text="Experimentation Sandbox",
    badge_tone="blue",
)

if not st.session_state.get("user_id"):
    st.error("Please sign in first to run ML comparison experiments and view saved experiment logs.")
    safe_page_link("pages/login.py", label="Sign In to Continue", icon="🔑")
    st.stop()

user_id = st.session_state.user_id

ok_ds, datasets, err_ds = api_get("/api/ml-comparison/datasets", params={"user_id": user_id}, timeout=10)
ok_alg, algos_reg, err_alg = api_get("/api/ml-comparison/algorithms", timeout=10)

if not ok_ds or not ok_alg:
    st.error(err_ds or err_alg or "Could not load ML comparison metadata from backend.")
    st.stop()

st.info(
    "**Production Safeguard:** Experiments run in an isolated sandbox (`experiments/`) and never overwrite "
    "the validated production models in `models/`. Never compare metrics across different datasets as directly equivalent."
)

tab_run, tab_history, tab_upload, tab_projects, tab_dnn, tab_xai = st.tabs([
    "🧪 Run Comparison Experiment",
    "🗂️ Saved Experiments & Version Comparison",
    "📂 Upload & Manage Datasets",
    "🧠 My Trained ML Projects",
    "🧬 Deep Neural Network Experiments",
    "🔍 Explainable AI (SHAP & LIME)",
])

# ==============================================================================
# TAB 1: RUN COMPARISON EXPERIMENT
# ==============================================================================
with tab_run:
    ds_map = {d["dataset_key"]: d for d in datasets if "error" not in d}
    if not ds_map:
        st.error("No valid datasets available.")
        st.stop()

    selected_ds = st.selectbox(
        "1. Select Disease Dataset",
        options=list(ds_map.keys()),
        format_func=lambda k: ds_map[k]["title"],
    )
    ds_info = ds_map[selected_ds]

    st.markdown(
        f"""
        <div class="hc-card" style="background-color:{COLORS['light_blue']}; border-color:#BFDBFE;">
            <strong>{ds_info['title']}</strong> &bull; Rows: <code>{ds_info['rows']}</code> &bull;
            Features: <code>{ds_info['feature_count']}</code> &bull; Target: <code>{ds_info['target_column']}</code> &bull;
            Fingerprint: <code>{ds_info['fingerprint']}</code><br>
            <span style="font-size:0.84rem; color:{COLORS['text_primary']};">
                Class Distribution: <code>{ds_info['class_distribution']}</code> |
                Missing Values: <code>{ds_info['missing_values_total']}</code> |
                Duplicates: <code>{ds_info['duplicate_rows']}</code>
            </span><br>
            <span style="font-size:0.82rem; color:{COLORS['text_secondary']};">{ds_info['notes']}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    avail_algos = {k: v for k, v in algos_reg.items() if v.get("available")}
    unavail_algos = [v["label"] for v in algos_reg.values() if not v.get("available")]
    if unavail_algos:
        st.caption(f"Optional algorithms not installed in environment: {', '.join(unavail_algos)}")

    with st.form("ml_experiment_form"):
        selected_algos = st.multiselect(
            "2. Select Candidate Algorithms",
            options=list(avail_algos.keys()),
            default=["logistic_regression", "random_forest", "svm_rbf"],
            format_func=lambda k: avail_algos[k]["label"],
        )

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            test_size = st.selectbox("Test Split", [0.20, 0.25, 0.30], index=0)
        with c2:
            cv_folds = st.selectbox("Stratified CV Folds", [3, 5, 10], index=1)
        with c3:
            tuning_method = st.selectbox(
                "Hyperparameter Tuning",
                ["none", "grid_search", "randomized_search"],
                format_func=lambda x: {"none": "Default (No Tuning)", "grid_search": "GridSearchCV", "randomized_search": "RandomizedSearchCV"}[x],
            )
        with c4:
            random_state = st.number_input("Random Seed", min_value=0, max_value=9999, value=42)

        run_btn = st.form_submit_button("🚀 Run Fair Evaluation Experiment", type="primary", width="stretch")

    if run_btn:
        if not selected_algos:
            st.error("Please select at least one candidate algorithm.")
        else:
            with st.spinner("Running leak-free preprocessing, Stratified K-Fold CV, and test evaluation..."):
                ok_r, status_r, exp_res, err_r = api_post(
                    "/api/ml-comparison/run",
                    {
                        "user_id": user_id,
                        "dataset_key": selected_ds,
                        "algorithms": selected_algos,
                        "test_size": test_size,
                        "cv_folds": cv_folds,
                        "tuning_method": tuning_method,
                        "random_state": int(random_state),
                        "save_artifacts": True,
                    },
                    timeout=180,
                )
            if ok_r and isinstance(exp_res, dict):
                st.session_state["last_ml_experiment"] = exp_res
                st.success(
                    f"Experiment batch `{exp_res['batch_id']}` completed on **{exp_res['dataset_title']}** "
                    f"(Train={exp_res['train_rows']}, Test={exp_res['test_rows']}, {exp_res['cv_folds']}-fold CV). "
                    f"Top CV candidate: **{exp_res['best_cv_candidate']}**."
                )
            else:
                st.error(err_r or f"Experiment failed (HTTP {status_r}).")

    last_exp = st.session_state.get("last_ml_experiment")
    if last_exp and last_exp.get("results"):
        results = last_exp["results"]
        st.markdown("---")
        st.markdown(f"### Evaluation Results — {last_exp['dataset_title']} (`{last_exp['batch_id']}`)")
        st.caption(
            f"Protocol: Stratified {int((1-last_exp['results'][0]['configuration']['test_size'])*100)}/"
            f"{int(last_exp['results'][0]['configuration']['test_size']*100)} split | "
            f"{last_exp['cv_folds']}-Fold StratifiedKFold CV | Tuning: `{last_exp['tuning_method']}`"
        )

        render_comparison_table(results)
        plot_performance_bar(results)

        c_roc, c_pr = st.columns(2)
        with c_roc:
            plot_roc_comparison(results)
        with c_pr:
            plot_pr_comparison(results)

        c_cv1, c_cv2 = st.columns(2)
        with c_cv1:
            plot_cv_variability(results)
        with c_cv2:
            plot_cv_folds_line(results)

        plot_train_vs_test_gap(results)

        st.markdown("#### Confusion Matrices (Test Set)")
        plot_confusion_matrices(results)

        st.markdown("#### Calibration, Learning Curves & Threshold Trade-offs")
        plot_calibration_curves(results)

        chosen_diag = st.selectbox(
            "Select Model for Learning Curve, Threshold Trade-off & Feature Importance",
            options=list(range(len(results))),
            format_func=lambda i: results[i]["algorithm_name"],
            key="perm_imp_sel",
        )
        c_lc, c_thr = st.columns(2)
        with c_lc:
            plot_learning_curve(results[chosen_diag])
        with c_thr:
            plot_threshold_analysis(results[chosen_diag])
        plot_permutation_importance(results[chosen_diag])

        with st.expander("📖 Overfitting, Class Imbalance & Metric Ranking Guide"):
            st.markdown(
                "- **Why Metrics Rank Models Differently:** Accuracy weights all errors equally and can mislead on imbalanced datasets; Recall prioritizes catching positives (fewer False Negatives); F1 balances Precision and Recall at a fixed 0.50 threshold; ROC-AUC evaluates ranking across all thresholds.\n"
                "- **Generalization Gap (`Train F1 - Test F1`):** Large positive gaps indicate potential overfitting to training folds; interpret alongside sample size and CV standard deviation.\n"
                "- **PR-AUC vs. ROC-AUC:** For imbalanced cohorts (e.g., ILPD Liver, NHANES), PR-AUC and Specificity/Recall trade-offs are more informative than Accuracy alone.\n"
                "- **Threshold Exploration:** Threshold curves illustrate Sensitivity vs. Specificity trade-offs without automatically selecting a clinical threshold."
            )

# ==============================================================================
# TAB 2: SAVED EXPERIMENTS & VERSION COMPARISON
# ==============================================================================
with tab_history:
    c_f, c_ref = st.columns([3, 1])
    with c_f:
        hist_ds = st.selectbox(
            "Filter Experiments by Dataset",
            options=["All"] + list(ds_map.keys()),
            format_func=lambda k: "All Datasets" if k == "All" else ds_map[k]["title"],
            key="hist_ds_filter",
        )
    with c_ref:
        st.markdown("<div style='height:1.7rem;'></div>", unsafe_allow_html=True)
        if st.button("🔄 Refresh Experiments", width="stretch"):
            st.rerun()

    params = {"user_id": user_id}
    if hist_ds != "All":
        params["dataset_name"] = hist_ds

    ok_e, exp_rows, err_e = api_get("/api/ml-comparison/experiments", params=params, timeout=10)
    if not ok_e:
        st.error(err_e or "Failed to load saved experiments.")
    elif not exp_rows:
        st.info("No saved experiments yet. Run a comparison experiment in the first tab.")
    else:
        st.success(f"Found {len(exp_rows)} saved experiment(s) in MySQL.")
        table_rows = []
        for e in exp_rows:
            m = e.get("metrics", {})
            cfg = e.get("configuration", {})
            table_rows.append(
                {
                    "Experiment ID": e["experiment_id"],
                    "Dataset": e["dataset_name"],
                    "Algorithm": e["algorithm_name"],
                    "Tuning": cfg.get("tuning_method", "none"),
                    "CV F1": m.get("cv_mean"),
                    "Test F1": m.get("f1_score"),
                    "ROC-AUC": m.get("roc_auc"),
                    "Gen Gap": m.get("generalization_gap_f1"),
                    "Created": e.get("created_at"),
                }
            )
        st.dataframe(pd.DataFrame(table_rows), width="stretch", hide_index=True)

        del_id = st.selectbox(
            "Select Experiment to Delete",
            options=[e["experiment_id"] for e in exp_rows],
            key="del_exp_select",
        )
        confirm_del = st.checkbox("Confirm permanent deletion of selected experiment", key="confirm_del_exp")
        if st.button("🗑️ Delete Selected Experiment", key="btn_del_exp"):
            if not confirm_del:
                st.warning("Please check 'Confirm permanent deletion of selected experiment' first.")
            else:
                ok_del, _, _, err_del = api_delete(
                    f"/api/ml-comparison/experiments/{del_id}",
                    params={"user_id": user_id},
                    timeout=8,
                )
                if ok_del:
                    st.success(f"Deleted `{del_id}`.")
                    st.rerun()
                else:
                    st.error(err_del or "Could not delete experiment.")

# ==============================================================================
# TAB 3: DYNAMIC DATASET UPLOAD & MANAGEMENT
# ==============================================================================
with tab_upload:
    st.markdown("#### Upload Custom CSV Dataset for Isolated Comparison")
    st.caption("Uploaded datasets are stored in `experiments/uploaded_datasets/` and never modify production models in `models/`. Binary classification CSVs (>=30 rows, >=10 samples per class) are supported.")
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"], key="ml_csv_uploader")
    if uploaded_file is not None:
        try:
            raw_text = uploaded_file.getvalue().decode("utf-8")
            import io as _io
            import pandas as _pd
            preview_df = _pd.read_csv(_io.StringIO(raw_text))
            st.dataframe(preview_df.head(5), width="stretch", hide_index=True)
            with st.form("upload_dataset_form"):
                u_title = st.text_input("Dataset Title", value=uploaded_file.name.rsplit(".", 1)[0])
                u_target = st.selectbox("Select Target Column (Binary)", options=list(preview_df.columns))
                u_notes = st.text_input("Notes (optional)", placeholder="Source, cohort, or preprocessing notes")
                if st.form_submit_button("📤 Upload & Validate Dataset", type="primary", width="stretch"):
                    ok_up, _, up_res, err_up = api_post(
                        "/api/ml-comparison/datasets/upload",
                        {
                            "user_id": user_id,
                            "title": u_title.strip() or uploaded_file.name,
                            "target_column": u_target,
                            "filename": uploaded_file.name,
                            "csv_content": raw_text,
                            "notes": u_notes.strip(),
                        },
                        timeout=20,
                    )
                    if ok_up:
                        st.success(f"Uploaded `{up_res.get('title')}` ({up_res.get('rows')} rows, {up_res.get('feature_count')} features). Select it in Tab 1 to run experiments!")
                        st.rerun()
                    else:
                        st.error(err_up or "Dataset validation failed.")
        except Exception as exc:
            st.error(f"Could not parse CSV file: {exc}")

    st.markdown("#### Manage Uploaded Custom Datasets")
    custom_ds = [d for d in datasets if d.get("is_custom") and d.get("owner_user_id") == user_id]
    if not custom_ds:
        st.info("No custom datasets uploaded yet for your account.")
    else:
        for cd in custom_ds:
            st.markdown(f"- **{cd['title']}** (`{cd['dataset_key']}`) — {cd['rows']} rows, {cd['feature_count']} features, target `{cd['target_column']}`")
        del_ds_key = st.selectbox("Select Custom Dataset to Delete", [c["dataset_key"] for c in custom_ds], key="del_custom_ds_sel")
        confirm_ds_del = st.checkbox("Confirm permanent deletion of custom dataset", key="confirm_del_custom_ds")
        if st.button("🗑️ Delete Custom Dataset", key="btn_del_custom_ds"):
            if not confirm_ds_del:
                st.warning("Please check 'Confirm permanent deletion of custom dataset' first.")
            else:
                ok_dd, _, _, err_dd = api_delete(f"/api/ml-comparison/datasets/{del_ds_key}", params={"user_id": user_id}, timeout=8)
                if ok_dd:
                    st.success(f"Deleted custom dataset `{del_ds_key}`.")
                    st.rerun()
                else:
                    st.error(err_dd or "Could not delete custom dataset.")

# ==============================================================================
# TAB 4: MY TRAINED ML PROJECTS (Task 9.1)
# ==============================================================================
with tab_projects:
    st.markdown("#### My Trained ML Projects (Isolated Candidate Sandbox)")
    st.caption("Tracks your 3 personal notebooks with explicit verification flags. Candidate models are saved under `experiments/user_projects/` and never overwrite production models in `models/`.")
    ok_upj, upj_list, err_upj = api_get("/api/ml-comparison/user-projects", timeout=10)
    if not ok_upj or not isinstance(upj_list, list):
        st.error(err_upj or "Could not load user ML projects.")
    else:
        p_cols = st.columns(3)
        for col, proj in zip(p_cols, upj_list):
            with col:
                ds_badge = "<span class='hc-badge hc-badge-green'>Dataset Ready</span>" if proj.get("raw_dataset_available") else "<span class='hc-badge hc-badge-amber'>Dataset Missing</span>"
                ev_badge = "<span class='hc-badge hc-badge-blue'>Evaluated</span>" if proj.get("evaluation_verified") else "<span class='hc-badge hc-badge-gray'>Not Evaluated</span>"
                st.markdown(
                    f"<div class='hc-card' style='height:100%;'>"
                    f"<strong style='font-size:1.02rem;'>{proj['project_name']}</strong><br>"
                    f"<div style='margin:0.35rem 0;'>{ds_badge} {ev_badge}</div>"
                    f"<div style='font-size:0.82rem; color:{COLORS['text_secondary']};'>"
                    f"<b>Notebook:</b> {proj['notebook_filename']}<br>"
                    f"<b>Problem:</b> {proj['problem_type']}<br>"
                    f"<b>Samples:</b> {proj.get('row_count_or_image_count') or 'Unavailable'}<br>"
                    f"<b>Model Artifact:</b> {'Available' if proj.get('trained_model_available') else 'Not Trained'}</div></div>",
                    unsafe_allow_html=True,
                )

        sel_pid = st.selectbox(
            "Open Project",
            options=[p["project_id"] for p in upj_list],
            format_func=lambda k: next(p["project_name"] for p in upj_list if p["project_id"] == k),
            key="open_user_proj_sel",
        )
        cur_proj = next(p for p in upj_list if p["project_id"] == sel_pid)

        st.markdown(
            f"<div class='hc-card'>"
            f"<b>Architecture & Pipeline:</b> {cur_proj['model_architecture']}<br>"
            f"<b>Target:</b> <code>{cur_proj['target_column']}</code> | "
            f"<b>Notebook Available:</b> <code>{cur_proj['notebook_available']}</code> | "
            f"<b>Raw Dataset:</b> <code>{cur_proj['raw_dataset_available']}</code> | "
            f"<b>Reproducible Pipeline:</b> <code>{cur_proj['reproducible_pipeline_available']}</code> | "
            f"<b>Evaluation Verified:</b> <code>{cur_proj['evaluation_verified']}</code><br>"
            f"<span style='font-size:0.84rem; color:{COLORS['text_secondary']};'>{cur_proj['notebook_caveat']}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )

        if sel_pid == "blood_cell_classification":
            ok_bv, bval, _ = api_get("/api/ml-comparison/user-projects/blood_cell_classification/validation", timeout=10)
            bval = bval if ok_bv and isinstance(bval, dict) else {"uploaded": False}
            if not bval.get("uploaded"):
                st.info("Dataset not uploaded. Please upload the original Blood Cell Image Dataset to continue.")

            zip_up = st.file_uploader("Upload Blood Cell Image Dataset (.zip with 6 class folders)", type=["zip"], key="bcc_zip_up")
            if zip_up is not None and st.button("📤 Upload & Validate Image ZIP", type="primary", key="btn_bcc_zip"):
                import base64 as _b64
                with st.spinner("Validating archive paths, 6 class folders, image readability, and duplicates..."):
                    b64_str = _b64.b64encode(zip_up.getvalue()).decode("ascii")
                    ok_z, _, z_res, err_z = api_post(
                        f"/api/ml-comparison/user-projects/{sel_pid}/upload-zip",
                        {"user_id": user_id, "filename": zip_up.name, "zip_base64": b64_str},
                        timeout=60,
                    )
                if ok_z:
                    st.success(f"Blood Cell Image Dataset validated ({z_res.get('total_image_count', 0)} images).")
                    st.rerun()
                else:
                    st.error(err_z or "ZIP validation failed.")

            if bval.get("uploaded"):
                st.markdown("#### Blood Cell Dataset Validation Summary")
                m1, m2, m3, m4, m5 = st.columns(5)
                m1.metric("Total Images", bval.get("total_image_count", 0))
                m2.metric("Formats", ", ".join(bval.get("supported_formats", [])) or "N/A")
                m3.metric("Invalid Images", bval.get("invalid_image_count", 0))
                m4.metric("Duplicates Skipped", bval.get("duplicate_image_count", 0))
                m5.metric("Status", str(bval.get("validation_status", "valid")).upper())

                cc = bval.get("class_counts") or {}
                if cc:
                    import plotly.express as _px
                    cc_df = pd.DataFrame([{"Class": k, "Images": v} for k, v in cc.items()])
                    fig_cc = _px.bar(cc_df, x="Class", y="Images", title="Class-Wise Image Distribution", color_discrete_sequence=[COLORS["primary"]])
                    fig_cc.update_layout(height=280, margin=dict(l=12, r=12, t=36, b=12), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig_cc, width="stretch")

                if bval.get("directory_structure"):
                    with st.expander("📁 Validated Dataset Directory Structure", expanded=False):
                        for dline in bval["directory_structure"]:
                            st.markdown(f"- `{dline}`")

                previews = bval.get("sample_previews") or []
                if previews:
                    st.markdown("#### Sample Image Previews (Real Uploaded Images)")
                    prev_cols = st.columns(min(6, len(previews)))
                    for pcol, prev in zip(prev_cols, previews):
                        with pcol:
                            st.image(prev["data_uri"], caption=prev["class_name"], width="stretch")

            st.markdown("---")
            st.markdown("#### 🔬 8-Class Blood Cell Image Prediction (Isolated Candidate Model)")
            ok_mi, minfo, _ = api_get("/api/ml-comparison/user-projects/blood_cell_classification/model-info", timeout=10)
            if ok_mi and isinstance(minfo, dict) and minfo.get("model_available"):
                ev_res = minfo.get("evaluation_results") or {}
                tmet = ev_res.get("test_metrics") or {}
                if tmet:
                    st.markdown(
                        f"<div class='hc-card'>"
                        f"<b>Selected Model:</b> <code>{minfo.get('selected_algorithm')}</code> ({minfo.get('input_size')}) &bull; "
                        f"<b>Untouched Test Accuracy:</b> <code>{tmet.get('accuracy')}</code> &bull; "
                        f"<b>Macro F1:</b> <code>{tmet.get('macro_f1')}</code></div>",
                        unsafe_allow_html=True,
                    )
                if ev_res.get("validation_comparison"):
                    with st.expander("📊 Four-Model Validation Comparison & Per-Class Test Metrics", expanded=False):
                        st.dataframe(pd.DataFrame(ev_res["validation_comparison"]).drop(columns=["loss_curve", "validation_scores"], errors="ignore"), width="stretch", hide_index=True)

                pred_img = st.file_uploader("Upload Blood Cell Image (.jpg, .jpeg, .png, .bmp)", type=["jpg", "jpeg", "png", "bmp"], key="bcc_pred_img")
                if pred_img is not None:
                    c_im, c_res = st.columns([1, 2])
                    with c_im:
                        st.image(pred_img.getvalue(), caption=pred_img.name, width="stretch")
                    with c_res:
                        if st.button("🔍 Predict Blood Cell Class", type="primary", key="btn_bcc_predict", width="stretch"):
                            import base64 as _b64p
                            with st.spinner("Running 64x64 RGB feature extraction and 8-class inference..."):
                                ok_p, _, p_res, err_p = api_post(
                                    "/api/ml-comparison/user-projects/blood_cell_classification/predict",
                                    {
                                        "user_id": user_id,
                                        "filename": pred_img.name,
                                        "image_base64": _b64p.b64encode(pred_img.getvalue()).decode("ascii"),
                                    },
                                    timeout=20,
                                )
                            if ok_p and isinstance(p_res, dict):
                                st.session_state["bcc_last_pred"] = p_res
                            else:
                                st.error(err_p or "Image prediction failed.")

                        last_p = st.session_state.get("bcc_last_pred")
                        if isinstance(last_p, dict) and last_p.get("predicted_class"):
                            st.success(f"**Predicted Class:** `{last_p['predicted_class'].upper()}` — **Confidence:** `{last_p['confidence_pct']}%`")
                            probs = last_p.get("probabilities") or {}
                            if probs:
                                import plotly.express as _pxp
                                p_df = pd.DataFrame([{"Class": k, "Probability": v} for k, v in probs.items()]).sort_values("Probability", ascending=False)
                                fig_p = _pxp.bar(p_df, x="Class", y="Probability", title="8-Class Probability Distribution", color_discrete_sequence=[COLORS["primary"]])
                                fig_p.update_layout(height=280, yaxis=dict(range=[0, 1.05]), margin=dict(l=12, r=12, t=36, b=12), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                                st.plotly_chart(fig_p, width="stretch")
                                st.dataframe(p_df, width="stretch", hide_index=True)
            else:
                st.info("Candidate blood cell model artifact is not trained yet.")

            st.warning("This academic AI model is designed for educational and research purposes only. It is not a substitute for professional medical diagnosis.")
        else:
            csv_up = st.file_uploader(f"Upload {cur_proj['project_name']} CSV", type=["csv"], key=f"csv_up_{sel_pid}")
            if csv_up is not None and st.button("Upload Project CSV", key=f"btn_csv_up_{sel_pid}"):
                ok_c, _, _, err_c = api_post(
                    f"/api/ml-comparison/user-projects/{sel_pid}/upload-csv",
                    {"user_id": user_id, "filename": csv_up.name, "csv_content": csv_up.getvalue().decode("utf-8")},
                    timeout=20,
                )
                if ok_c:
                    st.success("Project CSV uploaded and validated.")
                    st.rerun()
                else:
                    st.error(err_c)

            if cur_proj["raw_dataset_available"]:
                p_algos = st.multiselect(
                    "Algorithms for Reproducible Evaluation",
                    options=["logistic_regression", "random_forest", "decision_tree", "svm_rbf", "knn"],
                    default=["logistic_regression", "random_forest"],
                    key=f"proj_algos_{sel_pid}",
                )
                if st.button("🚀 Run Leakage-Free Project Evaluation", type="primary", key=f"btn_run_proj_{sel_pid}"):
                    if not p_algos:
                        st.warning("Select at least one algorithm.")
                    else:
                        with st.spinner("Running stratified training-fold evaluation..."):
                            ok_pr, _, pr_res, err_pr = api_post(
                                f"/api/ml-comparison/user-projects/{sel_pid}/run",
                                {"user_id": user_id, "algorithms": p_algos, "test_size": 0.2, "cv_folds": 5, "random_state": 42},
                                timeout=120,
                            )
                        if ok_pr:
                            st.success(f"Candidate saved: `{pr_res.get('model_artifact_path')}`")
                            st.rerun()
                        else:
                            st.error(err_pr)

        if cur_proj.get("latest_results"):
            st.markdown("#### Verified Held-Out Test Results")
            lr = cur_proj["latest_results"]
            rows_tbl = lr.get("results") or lr.get("validation_comparison") or []
            if rows_tbl:
                st.dataframe(
                    pd.DataFrame(rows_tbl).drop(columns=["confusion_matrix", "loss_curve", "validation_scores"], errors="ignore"),
                    width="stretch",
                    hide_index=True,
                )


# ==============================================================================
# TAB 5: DEEP NEURAL NETWORK EXPERIMENTS (PYTORCH)
# ==============================================================================
with tab_dnn:
    st.markdown("### Deep Neural Network Experiments")
    st.caption(
        "Train a configurable PyTorch Feed-Forward Neural Network (ANN) on structured healthcare datasets "
        "with leak-free training-split preprocessing, early stopping, and fair baseline comparison. "
        "Candidate models remain isolated in `experiments/user_projects/dnn_disease_prediction/` and are never auto-promoted."
    )

    dnn_ds_map = {d["dataset_key"]: d for d in datasets if "error" not in d}
    if not dnn_ds_map:
        st.warning("No datasets available for DNN training.")
    else:
        col_d1, col_d2 = st.columns([2, 1])
        with col_d1:
            preferred_order = [k for k in ["diabetes_pima", "heart_disease", "heart_disease_cleveland"] if k in dnn_ds_map]
            other_keys = [k for k in dnn_ds_map.keys() if k not in preferred_order]
            ordered_keys = preferred_order + other_keys
            dnn_ds_key = st.selectbox(
                "Dataset Selection",
                options=ordered_keys,
                format_func=lambda k: dnn_ds_map[k]["title"],
                key="dnn_ds_select",
            )
        with col_d2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔍 Validate Dataset", key="btn_dnn_validate", width="stretch"):
                with st.spinner("Validating dataset schema, missing values, and class balance..."):
                    ok_v, _, val_res, err_v = api_post(
                        "/api/dnn/validate-dataset",
                        {"dataset_key": dnn_ds_key},
                        timeout=15,
                    )
                if ok_v and isinstance(val_res, dict):
                    st.session_state["dnn_validation_info"] = val_res
                else:
                    st.error(err_v or "Dataset validation failed.")

        if st.session_state.get("dnn_validation_info"):
            vi = st.session_state["dnn_validation_info"]
            if vi.get("dataset_key") == dnn_ds_key:
                st.success(
                    f"Validated **{vi['title']}**: {vi['rows']} rows, {vi['feature_count']} features, "
                    f"task=`{vi['task_type']}`, classes={vi['class_distribution']}, imbalance ratio={vi['imbalance_ratio']}"
                )

        with st.expander("⚙️ Neural Network Architecture & Training Configuration", expanded=True):
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                n_layers = st.selectbox("Hidden Layer Count", [1, 2, 3, 4], index=1, key="dnn_n_layers")
                neurons_base = st.selectbox("Neurons (First Hidden Layer)", [32, 64, 128, 256], index=1, key="dnn_neurons")
            with c2:
                lr = st.select_slider(
                    "Learning Rate (Adam)",
                    options=[0.0001, 0.0005, 0.001, 0.003, 0.005, 0.01],
                    value=0.001,
                    key="dnn_lr",
                )
                batch_size = st.selectbox("Batch Size", [16, 32, 64, 128], index=1, key="dnn_batch")
            with c3:
                epochs = st.slider("Max Epochs", min_value=10, max_value=200, value=60, step=10, key="dnn_epochs")
                patience = st.slider("Early Stopping Patience", min_value=3, max_value=30, value=10, key="dnn_patience")
            with c4:
                dropout = st.slider("Dropout Rate", min_value=0.0, max_value=0.6, value=0.2, step=0.05, key="dnn_dropout")
                weight_decay = st.select_slider(
                    "L2 Weight Decay",
                    options=[0.0, 1e-5, 1e-4, 1e-3, 1e-2],
                    value=1e-4,
                    key="dnn_wd",
                )
            c_bn, c_seed = st.columns(2)
            with c_bn:
                use_bn = st.checkbox("Use Batch Normalization", value=True, key="dnn_bn")
            with c_seed:
                dnn_seed = st.number_input("Random Seed", min_value=0, max_value=99999, value=42, key="dnn_seed")

            hidden_layers_cfg = [max(8, neurons_base // (2 ** i)) for i in range(int(n_layers))]
            st.caption(f"Configured Hidden Architecture: `{hidden_layers_cfg}` (Activation: `ReLU`, Scheduler: `ReduceLROnPlateau`)")

        if st.button("🚀 Train PyTorch ANN & Compare Baselines", type="primary", key="btn_dnn_train", width="stretch"):
            with st.spinner("Training PyTorch ANN and evaluating Logistic Regression, Random Forest, and Gradient Boosting on untouched test set..."):
                ok_tr, _, tr_res, err_tr = api_post(
                    "/api/dnn/train",
                    {
                        "dataset_key": dnn_ds_key,
                        "hidden_layers": hidden_layers_cfg,
                        "learning_rate": float(lr),
                        "batch_size": int(batch_size),
                        "epochs": int(epochs),
                        "dropout": float(dropout),
                        "weight_decay": float(weight_decay),
                        "early_stopping_patience": int(patience),
                        "use_batch_norm": bool(use_bn),
                        "random_state": int(dnn_seed),
                    },
                    timeout=180,
                )
            if ok_tr and isinstance(tr_res, dict):
                st.session_state["dnn_latest_result"] = tr_res
                st.success(f"PyTorch ANN experiment completed: `{tr_res.get('experiment_id')}`")
            else:
                st.error(err_tr or "DNN training failed.")

        # Load saved DNN experiments list
        ok_dl, dnn_hist_list, _ = api_get("/api/dnn/experiments", params={"user_id": user_id}, timeout=10)
        if ok_dl and isinstance(dnn_hist_list, list) and dnn_hist_list:
            sel_dnn_exp = st.selectbox(
                "Load Saved PyTorch ANN Experiment",
                options=[e["experiment_id"] for e in dnn_hist_list],
                format_func=lambda eid: next(
                    (f"{e['experiment_id']} ({e['dataset_name']} — Acc: {e.get('test_metrics', {}).get('accuracy', 'N/A')})" for e in dnn_hist_list if e["experiment_id"] == eid),
                    eid,
                ),
                key="dnn_saved_sel",
            )
            if st.button("📂 Load Selected Experiment Results", key="btn_dnn_load"):
                ok_det, det_res, err_det = api_get(f"/api/dnn/experiments/{sel_dnn_exp}", timeout=10)
                if ok_det and isinstance(det_res, dict):
                    st.session_state["dnn_latest_result"] = det_res
                else:
                    st.error(err_det or "Failed to load experiment details.")

        dnn_res = st.session_state.get("dnn_latest_result")
        if isinstance(dnn_res, dict) and dnn_res.get("evaluation_results"):
            ev = dnn_res["evaluation_results"]
            mc = dnn_res["model_config"]
            hist = dnn_res.get("training_history", [])
            ann_m = ev["ann_metrics"]

            st.markdown("---")
            st.markdown(
                f"""
                <div class="hc-card" style="background-color:#EFF6FF; border-color:#BFDBFE;">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                        <strong>🧬 Candidate Experiment: <code>{dnn_res.get('experiment_id')}</code></strong>
                        <span class="hc-badge hc-badge-amber">CANDIDATE ISOLATED (NOT IN PRODUCTION)</span>
                    </div>
                    <p style="font-size:0.86rem; margin:0.4rem 0 0 0; color:{COLORS['text_secondary']};">
                        Loss: <code>{mc.get('loss_function')}</code> &bull; Best Epoch: <code>{mc.get('best_epoch')}/{mc.get('epochs_trained')}</code> &bull;
                        Best Val Loss: <code>{mc.get('best_val_loss')}</code> &bull; Splits (Train/Val/Test): <code>{ev.get('split_sizes')}</code>
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.warning(ev.get("disclaimer", "Educational research output only."))

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("ANN Test Accuracy", f"{ann_m['accuracy']*100:.2f}%")
            k2.metric("ANN Test F1-Score", f"{ann_m['f1_score']*100:.2f}%")
            k3.metric("ANN ROC-AUC", f"{ann_m['roc_auc']:.4f}" if ann_m.get("roc_auc") is not None else "N/A")
            k4.metric("Generalization Gap", f"{ann_m['generalization_gap']:+.4f}")

            g1, g2 = st.columns(2)
            with g1:
                plot_dnn_loss_curves(hist)
            with g2:
                plot_dnn_accuracy_curves(hist)

            comp_rows = ev.get("baseline_comparison", [])
            plot_dnn_baseline_comparison(comp_rows)

            c_tbl, c_cm = st.columns([1.4, 1])
            with c_tbl:
                st.markdown("#### Model Comparison Metrics (Untouched Test Set)")
                df_comp = pd.DataFrame(comp_rows).drop(columns=["confusion_matrix"], errors="ignore")
                st.dataframe(df_comp, width="stretch", hide_index=True)
            with c_cm:
                plot_dnn_confusion_matrix(ann_m.get("confusion_matrix", []), mc.get("class_names", []))


# ==============================================================================
# TAB 6: EXPLAINABLE AI (SHAP & LIME)
# ==============================================================================
with tab_xai:
    render_xai_explain_section(user_id=user_id)

with st.expander("🧪 Task 29 — Isolated Experimental Candidates (Diabetes, Kidney, Blood Cell 6-Class & Obesity)", expanded=False):
    st.caption("Experimental models stored under `models/experimental/` are isolated from production models (`models/`).")
    ok_exp, exp_cat, err_exp = api_get("/api/prediction/experimental/models", timeout=10)
    if ok_exp and isinstance(exp_cat, dict):
        summary_rows = []
        for k in ("diabetes", "kidney"):
            info = exp_cat.get(k, {})
            meta = info.get("metadata", {})
            sel_name = meta.get("selected_model", "N/A")
            sel_m = next((c for c in meta.get("candidates", []) if c.get("model_name") == sel_name), {})
            summary_rows.append({
                "Dataset": k.title(),
                "Status": info.get("status", "unknown"),
                "Selected Candidate": sel_name,
                "Test Accuracy": sel_m.get("test_accuracy", "N/A"),
                "Test Macro F1": sel_m.get("test_f1_macro", "N/A"),
                "Test ROC-AUC": sel_m.get("test_roc_auc", "N/A"),
                "Production Key": info.get("production_model_key", ""),
            })
        bc_info = exp_cat.get("blood_cell_6class", {})
        bc_meta = bc_info.get("metadata", {})
        summary_rows.append({
            "Dataset": "Blood Cell (6-Class)",
            "Status": bc_info.get("status", "unknown"),
            "Selected Candidate": "ResNet18 (6-Class Transfer)",
            "Test Accuracy": bc_meta.get("test_accuracy", "N/A"),
            "Test Macro F1": bc_meta.get("test_f1_macro", "N/A"),
            "Test ROC-AUC": "N/A (6-class)",
            "Production Key": "8-class system primary",
        })
        ob_info = exp_cat.get("obesity", {})
        summary_rows.append({
            "Dataset": "Obesity Level",
            "Status": ob_info.get("status", "BLOCKED / NOT TESTED"),
            "Selected Candidate": "None (CSV missing)",
            "Test Accuracy": "NOT TESTED",
            "Test Macro F1": "NOT TESTED",
            "Test ROC-AUC": "NOT TESTED",
            "Production Key": ob_info.get("production_model_key", "obesity_classification"),
        })
        st.dataframe(pd.DataFrame(summary_rows), width="stretch", hide_index=True)
    else:
        st.info(err_exp or "Experimental candidate metadata could not be loaded.")
