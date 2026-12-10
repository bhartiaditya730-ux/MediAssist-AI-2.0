# Academic Viva Voce & External Examiner Q&A Guide

**Project Title:** AI-Based Healthcare Assistance and Disease Prediction System  
**Academic Level:** Second-Year B.Tech Artificial Intelligence and Machine Learning  
**Target Evaluation:** University External Viva, Capstone Presentation, Project Defense  

---

## Section 1: Machine Learning & Data Science Concepts

### Q1: What is data leakage, and how did you guarantee zero target leakage in your project?
**Model Answer:**  
Data leakage occurs when information from outside the training dataset (such as the validation or test split) is inadvertently used to train the model, resulting in overly optimistic evaluation metrics that fail to generalize to production.  
In our project, we eliminated leakage by:
1. Partitioning raw data into 80% train and 20% test splits prior to applying any preprocessing transformations.
2. Encapsulating all imputations (`SimpleImputer`), categorical encodings (`OneHotEncoder`), and feature scalers (`StandardScaler`) inside `sklearn.pipeline.Pipeline` and `ColumnTransformer`.
3. Calling `.fit()` exclusively on the training partition and `.transform()` on the test partition.
4. Using 5-fold cross-validation solely within the 80% training set for model selection, keeping the test set untouched until final evaluation.

---

### Q2: Why did you select `HistGradientBoostingClassifier` for the large clinical diabetes dataset?
**Model Answer:**  
The clinical diabetes dataset contains 96,146 records after deduplication. Traditional gradient boosting algorithms (`GradientBoostingClassifier`) evaluate every split point on continuous features, leading to computational bottlenecks ($O(\text{samples} \times \text{features})$).  
`HistGradientBoostingClassifier` bins continuous numerical features into 256 discrete integer bins (similar to LightGBM). This reduces split evaluation complexity to $O(\text{bins})$, running over 10x faster with lower memory usage. Furthermore, it natively supports `class_weight='balanced'`, which was critical for addressing our dataset's 91.2% to 8.8% class imbalance. It achieved our highest cross-validation $F_1$-score (0.6414) and a test ROC-AUC of 0.9772.

---

### Q3: Why is Recall (Sensitivity) more important than Precision or Accuracy in clinical disease screening?
**Model Answer:**  
In medical screening, the cost of a **False Negative** (failing to detect a patient who actually has diabetes) is far higher than the cost of a **False Positive** (flagging a healthy patient for confirmatory laboratory testing). A missed diagnosis allows disease progression and chronic microvascular damage.  
Accuracy is misleading on imbalanced datasets (a naive model predicting "healthy" for everyone would achieve 91.18% accuracy while failing 100% of diabetic patients). By using balanced class weighting, our model achieved **91.27% recall**, capturing 1,548 out of 1,696 actual diabetic patients in the test set.

---

### Q4: Why did your lung cancer model achieve only 51.33% accuracy? Did your model fail?
**Model Answer:**  
No, the algorithm did not fail; rather, our empirical evaluation uncovered a fundamental dataset quality limitation. The 3,000-row `lungcancer.csv` dataset consists of synthetic survey symptoms where symptom distributions between positive and negative classes are statistically independent (near-zero mutual information).  
We proved this by calculating the **Brier score (0.2510)** across Naive Bayes, Decision Trees, Random Forests, and Logistic Regression. A Brier score of 0.25 is mathematically equivalent to a random 50/50 coin toss ($0.5^2 = 0.25$). Rather than fabricating misleading accuracy, our project demonstrates scientific integrity by disclosing this limitation in the UI and technical report, explaining that reliable lung cancer screening requires radiological imaging (Low-Dose CT) rather than symptom surveys alone.

---

### Q5: What is the Brier score, and what do your scores indicate?
**Model Answer:**  
The Brier score measures the mean squared difference between predicted probabilities and actual binary outcomes:
$$\text{Brier} = \frac{1}{N} \sum_{i=1}^N (p_i - y_i)^2$$
It assesses probability calibration: scores closer to 0 represent perfect calibration, while 0.25 represents an uninformative random guess on balanced classes.
- **Large Clinical Diabetes:** Brier score = **0.0589** (superb probability calibration).
- **PIMA Diabetes:** Brier score = **0.1754** (good calibration on small $N=768$).
- **Lung Cancer Survey:** Brier score = **0.2510** (random guessing, confirming synthetic noise).

---

### Q6: What does the reported "99.98%" figure mean? Is it the model's accuracy?
**Model Answer:**  
No, 99.98% is **not** the model's accuracy. It is the individual **predicted posterior probability** ($\hat{P}(Y=1 \mid X)$) output by the model for an extreme high-risk clinical case ($\text{HbA1c}=7.5\%$, $\text{Glucose}=180\text{ mg/dL}$, $\text{BMI}=32.5$, $\text{Age}=55$). In our API and UI, we explicitly label this as `probability_score` to prevent users from mistaking a statistical probability for confirmed diagnostic confidence.

---

## Section 2: Software Architecture & Full-Stack Development

### Q7: Why did you decouple Streamlit and FastAPI into separate services instead of running everything inside Streamlit?
**Model Answer:**  
Decoupling the frontend from the backend provides key architectural benefits:
1. **Separation of Concerns:** Streamlit specializes in reactive UI rendering, while FastAPI manages business logic, data validation, database pooling, and inference.
2. **Scalability:** The FastAPI backend can be scaled horizontally behind a load balancer to serve multiple clients (web, mobile, or hospital EHR systems) through standard REST JSON contracts.
3. **Resource Efficiency:** Heavy machine learning models remain cached in the backend memory rather than being reloaded upon every Streamlit session reload.

---

### Q8: Why did you use Pydantic schemas in FastAPI?
**Model Answer:**  
Pydantic provides runtime data validation and serialization using standard Python type annotations. It enforces strict data contracts:
- If a client omits mandatory biometric parameters (e.g., HbA1c or BMI), FastAPI immediately returns **HTTP 422 Unprocessable Entity**.
- It prevents type-coercion bugs (e.g., passing strings into numeric matrix features).
- It automatically generates interactive OpenAPI documentation at `/api/docs` (Swagger UI).

---

### Q9: How does the system handle database connection pooling, and why is it important?
**Model Answer:**  
In `backend/database.py`, we implement a connection pool using `mysql.connector.pooling.MySQLConnectionPool` (`pool_name="healthcare_pool"`, `pool_size=5`).  
Opening and closing a raw TCP database socket for every incoming HTTP request creates high latency and risks socket exhaustion under concurrent traffic. The pool maintains active pre-authenticated database connections, leasing them to worker threads for query execution and returning them immediately to the pool.

---

### Q10: How do you protect passwords in your system?
**Model Answer:**  
Passwords are never stored in plain text. When a patient registers, `backend/services/auth.py` hashes the password using **Bcrypt** with a cryptographic salt and an adaptive work factor (cost 12). During login, `bcrypt.checkpw()` compares the candidate password against the stored hash.

---

## Section 3: Database & MySQL Optimization

### Q11: Why did you choose MySQL over SQLite or MongoDB?
**Model Answer:**  
1. **Relational Integrity:** Healthcare data is inherently structured and relational (patients have profiles, health visits, and prediction histories). Foreign key constraints (`ON DELETE CASCADE`) ensure data consistency.
2. **ACID Transactions:** MySQL InnoDB guarantees Atomicity, Consistency, Isolation, and Durability, essential for patient records.
3. **Multi-User Concurrency:** Unlike SQLite, which locks the entire database file on write operations, MySQL supports row-level locking, allowing concurrent API writes without blocking reads.

---

### Q12: Why did you use `specialties(191)` for the index on `hospitals.specialties`?
**Model Answer:**  
In MySQL InnoDB using the `utf8mb4` character set, each character can consume up to 4 bytes. MySQL's legacy maximum index key prefix length is 767 bytes ($767 / 4 \approx 191$ characters). Creating a standard B-Tree index on a `TEXT` column without specifying a prefix length triggers an error (`BLOB/TEXT column used in key specification without a key length`). Specifying `specialties(191)` indexes the first 191 characters, complying with InnoDB constraints while optimizing search performance.

---

### Q13: What is the purpose of the composite index `(user_id, created_at)` on `prediction_history`?
**Model Answer:**  
The patient dashboard regularly queries:
`SELECT * FROM prediction_history WHERE user_id = ? ORDER BY created_at DESC`.  
A composite index on `(user_id, created_at)` allows the MySQL query optimizer to filter directly to the user's records and read them in sorted chronological order in $O(\log N)$ time, avoiding costly full table scans and temporary file sorts (`Using filesort`).

---

## Section 4: Academic Safety, Ethics & Limitations

### Q14: What ethical safeguards are implemented to prevent medical misuse?
**Model Answer:**  
1. **Prominent Disclaimers:** Every response from the API and every tab on the Streamlit frontend displays a visible disclaimer: *"Academic decision-support estimate only. Not a medical diagnosis or treatment confirmation."*
2. **No Prescriptions:** The system never prescribes drug dosages or curative courses.
3. **Actionable Clinical Referrals:** High-risk outputs advise scheduling confirmatory laboratory tests (Fasting Plasma Glucose) and consulting licensed physicians.
4. **Data Isolation:** User prediction history is isolated by authenticated user IDs, preventing cross-patient data exposure.

---

### Q15: If given more time and computational resources, how would you extend this project?
**Model Answer:**  
1. **Multimodal Deep Learning:** Integrate Convolutional Neural Networks (CNNs) / Vision Transformers to analyze medical imaging (chest X-rays and CT scans) to overcome survey limitations.
2. **IoT Wearables Integration:** Ingest real-time continuous glucose monitor (CGM) and smartwatch telemetry via Bluetooth Low Energy (BLE) APIs.
3. **FHIR Standard Compliance:** Implement HL7/FHIR data models to enable seamless interoperability with real hospital Electronic Health Record (EHR) systems.
4. **Stateless JWT Tokens:** Migrate authentication to JSON Web Tokens (JWT) with short lifespans and refresh token rotation.
