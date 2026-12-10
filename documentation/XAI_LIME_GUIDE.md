# LIME Guide (Local Interpretable Model-agnostic Explanations)

## 1. What is LIME?

LIME explains an individual prediction by generating perturbed samples around the input $x$, querying the exact production `pipeline.predict_proba`, weighting perturbations by proximity to $x$, and fitting a sparse local linear surrogate model.

## 2. SHAP vs. LIME

| Aspect | SHAP | LIME |
| --- | --- | --- |
| Foundation | Shapley values (game theory) | Local linear surrogate around $x$ |
| Additive Consistency | Exact for `LinearExplainer` / `TreeExplainer` | Approximate (measured by local surrogate $R^2$) |
| Scope | Both local and global (`mean(|SHAP|)`) | Local only |
| Reproducibility | Deterministic for Linear/Tree | Controlled via `random_state=42` |

## 3. LIME Local Fidelity

LIME reports a local surrogate $R^2$ (`local_fidelity_r2`) measuring how closely the local linear surrogate approximates the black-box model in the neighborhood of $x$. Low $R^2$ on a given instance indicates high local non-linearity rather than a failure of the underlying model.
