# SHAP Guide (SHapley Additive exPlanations)

## 1. What is SHAP?

SHAP uses cooperative game theory (Shapley values) to attribute the difference between a model's prediction $f(x)$ and the baseline expected value $E[f(X)]$ across each input feature $i$:

$$f(x) = \phi_0 + \sum_{i=1}^{M} \phi_i$$

This property is called **additive consistency** (or local accuracy).

## 2. Explainer Selection in MediAssist AI

- **`LinearExplainer` (`diabetes_pima`):** Exact Shapley values for `LogisticRegression` in log-odds space.
- **`TreeExplainer` (`liver_disease`, `nhanes_cardiometabolic`):** Exact Shapley values for `RandomForestClassifier` in probability space.
- **`KernelExplainer` (`heart_disease`, `heart_disease_cleveland`, `kidney_disease`):** Model-agnostic weighted linear approximation for `CalibratedClassifierCV(SVC)` using a bounded `n=35` background sample (`nsamples=80`).

## 3. Global vs. Local SHAP

- **Local SHAP:** Explains one individual prediction (`plot_shap_local_waterfall`).
- **Global SHAP:** Averages `|SHAP|` across a reference sample (`plot_global_shap_importance`) to show which features matter most overall across the dataset. Neither implies medical causation.
