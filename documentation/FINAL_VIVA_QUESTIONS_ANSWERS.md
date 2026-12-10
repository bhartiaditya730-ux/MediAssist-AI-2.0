# MediAssist AI – 50 Faculty Viva Questions & Answers (`FINAL_VIVA_QUESTIONS_ANSWERS.md`)

### Project Objective & Architecture (Q1–Q8)
1. **What is MediAssist AI?** An academic healthcare decision-support platform combining ML disease risk screening, RAG health assistance, hospital discovery, and consent-gated doctor/admin portals.
2. **What problem does it solve?** Unifies fragmented symptom logging, preliminary risk estimation, grounded health Q&A, hospital search, and consented doctor review.
3. **Why choose a decoupled FastAPI + Streamlit architecture?** Separates UI rendering (Streamlit) from business logic, ML inference, and security enforcement (FastAPI), allowing independent testing and API reuse.
4. **Why Uvicorn?** Uvicorn is an ASGI server that runs FastAPI asynchronously with high throughput.
5. **Why MySQL 8.0.45 instead of SQLite?** MySQL provides concurrent multi-user connections, strict foreign-key integrity (`18` FKs), ENUM types, and production-grade indexing.
6. **What is the role of `api_client.py`?** Centralizes all frontend HTTP requests and automatically attaches the `Authorization: Bearer <token>` header and handles `401` session expiration.
7. **How is the UI themed consistently?** `frontend/components/style.py` defines a shared `#2196F3` / `#F7FAFE` CSS design system with Inter/Poppins typography and reusable cards.
8. **Does this system replace a doctor?** No; it is strictly an educational decision-support tool with mandatory disclaimers.

### Python & Machine Learning Algorithms (Q9–Q18)
9. **Which 6 production disease models are active?** Heart Disease (Combined), Heart Disease (Cleveland), Diabetes (PIMA), Liver Disease (ILPD), Kidney Disease (CKD), and NHANES Cardiometabolic.
10. **How does Logistic Regression work?** Models log-odds as a linear combination of features and applies the sigmoid function to output class probabilities.
11. **How does a Decision Tree classify?** Recursively splits features using impurity criteria (Gini/Entropy) into interpretable decision rules.
12. **How does Random Forest improve on Decision Trees?** Trains an ensemble of trees on bootstrap samples and random feature subsets (bagging), reducing variance and overfitting.
13. **What is Extra Trees?** Randomized trees that choose split thresholds randomly, providing fast training and variance reduction.
14. **How does SVM (RBF) work?** Finds a maximum-margin hyperplane in a nonlinear kernel-mapped feature space.
15. **How does KNN classify?** Predicts by majority vote among the `k` closest training points in scaled feature space.
16. **How does Gradient Boosting work?** Builds trees sequentially where each new tree fits the residual errors of the previous ensemble.
17. **What is an MLP Classifier?** A Multi-Layer Perceptron neural network with hidden layers (`256, 128`) trained via backpropagation and early stopping.
18. **Why keep `experiments/` separate from `models/`?** So user comparisons and custom uploads never overwrite validated production pipelines.

### Preprocessing, Evaluation & Leakage (Q19–Q28)
19. **What is data leakage?** When test-set information (e.g., global mean/median or scaler fit) leaks into training, inflating scores.
20. **How did you prevent data leakage?** Wrapped `SimpleImputer`, `StandardScaler`, and `OneHotEncoder` inside Scikit-learn `Pipeline` / `ColumnTransformer` fitted strictly on training folds.
21. **How were zero-coded missing values handled in PIMA Diabetes?** Zeroes in `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, and `BMI` are masked to `NaN` and median-imputed inside training folds.
22. **Why is Accuracy insufficient on imbalanced datasets like NHANES?** Predicting only the majority class gives high accuracy while missing positive cases; Recall, F1-score, and ROC-AUC are essential.
23. **Define Precision and Recall.** Precision = `TP/(TP+FP)`; Recall = `TP/(TP+FN)` (vital in healthcare to minimize false negatives).
24. **What is F1-score?** The harmonic mean of Precision and Recall (`2*P*R/(P+R)`).
25. **What is a Confusion Matrix?** A table of `TN, FP, FN, TP` (or `8×8` for Blood Cell classes) showing per-class errors.
26. **What is Stratified K-Fold CV?** Splits data into `k` folds while preserving class proportions in every fold.
27. **What is ROC-AUC?** Area under the True Positive Rate vs False Positive Rate curve across probability thresholds.
28. **Difference between overfitting and underfitting?** Overfitting memorizes training noise (high train, low test); underfitting fails to capture patterns (low train and test).

### RAG, Embeddings & Gemini Integration (Q29–Q36)
29. **What is RAG?** Retrieval-Augmented Generation: retrieving relevant passages from a trusted knowledge base before answering.
30. **Why use RAG in healthcare?** Grounds responses in verified WHO/CDC/NIH/MedlinePlus sources and reduces hallucination.
31. **What are embeddings & Sentence Transformers?** Dense numeric vectors capturing semantic meaning; `all-MiniLM-L6-v2` encodes text into L2-normalized `float32` vectors.
32. **What is FAISS?** Facebook AI Similarity Search, an efficient vector index (`index.faiss`) for nearest-neighbor cosine/inner-product search.
33. **How does the chatbot operate without a Gemini API key?** In **Retrieval-Only Fallback Mode**, returning retrieved passages and source citations transparently.
34. **How is Gemini integrated securely?** Using `google-genai` (`gemini-4-hydrogen`) with `GEMINI_API_KEY` kept solely in backend `.env`, `store=False`, and automatic fallback on error.
35. **How are prompt injections handled?** `safety_service.py` detects override attempts (e.g., "ignore previous instructions") before RAG/LLM execution, and `rag_service.py` treats retrieved text as untrusted data.
36. **How are emergency symptoms handled?** Keywords like `chest pain` or `difficulty breathing` trigger immediate urgent-care redirection.

### Database, Security & RBAC (Q37–Q44)
37. **How are passwords stored?** Salted `bcrypt` hashes; plaintext passwords are never stored or logged.
38. **How do Bearer tokens work?** HMAC-SHA256 signed JSON payloads containing `sub`, `role`, `jti`, `iat`, and `exp`.
39. **How does persistent token revocation work?** On logout, `jti` and `expires_at` are saved in MySQL `revoked_tokens`; tokens remain invalid (`401`) even after FastAPI restarts.
40. **How is public registration secured?** `POST /api/users/register` always forces `role='patient'`, blocking role escalation.
41. **How is doctor access gated?** Requires Admin approval (`verification_status='approved'`) AND patient-approved consent (`consent_status='approved'`).
42. **What happens when a patient revokes consent?** `POST /api/patient/consent/{id}/revoke` immediately blocks doctor access with `403 Forbidden`.
43. **Can Admins read patient clinical records?** No; `authorize_patient_clinical_access` explicitly denies Admins (`403`) from reading clinical records/predictions.
44. **How is SQL injection prevented?** Parameterized `%s` queries via `mysql-connector-python` throughout `backend/database.py`.

### Blood Cell Classification, Limitations & Future Scope (Q45–Q50)
45. **Why name it Blood Cell Image Classification instead of Cancer Detection?** The 8 classes (`basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`) represent cell types, not confirmed cancer diagnoses.
46. **Why were `ig` and `neutrophil` preserved?** Silently discarding 2 of 8 classes in the uploaded dataset would misrepresent the data; all 8 classes are mapped `0..7`.
47. **Why use `64×64` features + `MLPClassifier` instead of `224×224` EfficientNetB3?** The compressed dataset is `63×64`/`64×64` (`17,075` unique images) and Windows Python 3.12 lacks native TF GPU support; `MLPClassifier` achieved `90.75%` untouched test accuracy cleanly in `venv`.
48. **How were duplicate images handled?** Exact SHA-256 deduplication removed `17` duplicates before `70/15/15` splitting, guaranteeing `0` train/val/test leakage.
49. **What are the main limitations?** Retrieval-only chatbot fallback without an API key, `DEMO DATA (UNVERIFIED)` hospital entries, fixed-TTL tokens, and academic (non-clinical) ML models.
50. **What is the future scope?** Clinically validated multi-center datasets, live verified hospital APIs, refresh-token rotation, and GPU-accelerated deep CNNs in WSL2/Linux.
