# Task 17 – Explainable AI (XAI) Viva & Technical Q&A

1. **What is the difference between local and global explanations?**  
   A **local explanation** (SHAP waterfall / LIME) explains why the model produced a specific probability for *one* input record. A **global explanation** (`mean(|SHAP|)`) summarizes which features influence the model *overall* across a dataset.

2. **Why do positive and negative SHAP values matter?**  
   A positive SHAP value means that feature's value pushed the model's output *upward* toward the explained class (e.g., Elevated Risk), while a negative SHAP value pushed it *downward*.

3. **Why did you use different SHAP explainers across the 6 production models?**  
   `diabetes_pima` uses `LogisticRegression` (`LinearExplainer`), `liver_disease` and `nhanes_cardiometabolic` use `RandomForestClassifier` (`TreeExplainer`), and `heart_disease`, `heart_disease_cleveland`, and `kidney_disease` use `CalibratedClassifierCV(SVC)` (`KernelExplainer` with a bounded `n=35` background sample).

4. **Why does XAI not prove medical causation?**  
   SHAP and LIME measure how a statistical model weighted correlated input features in training data; correlation in a model does not establish biological causation or a clinical diagnosis.

5. **How do you guarantee XAI never changes production predictions?**  
   XAI loads `models/<model_id>/model.joblib` read-only, computes `pipeline.predict_proba` directly, and `test_xai_e2e.py` asserts exact probability equality before and after XAI.
