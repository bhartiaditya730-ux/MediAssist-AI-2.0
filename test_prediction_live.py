import requests
import json

BASE = "http://127.0.0.1:8000/api/prediction"
USER_ID = 5

print("1. Checking Models Endpoint:")
res = requests.get(f"{BASE}/models")
print(f"Status: {res.status_code}")
print(json.dumps(res.json(), indent=2))

print("\n2. Testing Diabetes Prediction (High Risk):")
payload_diab_high = {
    "user_id": USER_ID,
    "prediction_type": "diabetes",
    "model_choice": "large",
    "age": 55,
    "gender": "Male",
    "bmi": 32.5,
    "hypertension": 1,
    "heart_disease": 0,
    "smoking_history": "former",
    "HbA1c_level": 7.5,
    "blood_glucose_level": 180.0,
    "symptoms": ["Fatigue", "Excessive thirst"]
}
res = requests.post(f"{BASE}/predict", json=payload_diab_high)
print(f"Status: {res.status_code}")
print(json.dumps(res.json(), indent=2))

print("\n3. Testing Diabetes Prediction (Low Risk):")
payload_diab_low = {
    "user_id": USER_ID,
    "prediction_type": "diabetes",
    "model_choice": "large",
    "age": 25,
    "gender": "Female",
    "bmi": 21.0,
    "hypertension": 0,
    "heart_disease": 0,
    "smoking_history": "never",
    "HbA1c_level": 4.8,
    "blood_glucose_level": 90.0,
    "symptoms": []
}
res = requests.post(f"{BASE}/predict", json=payload_diab_low)
print(f"Status: {res.status_code}")
print(f"Disease: {res.json().get('predicted_disease')}, Confidence: {res.json().get('confidence')}%")

print("\n4. Testing Lung Cancer Symptom Prediction:")
payload_lung = {
    "user_id": USER_ID,
    "prediction_type": "lung_cancer",
    "age": 60,
    "gender": "Male",
    "symptoms": ["Cough", "Shortness of breath", "Chest pain", "Smoking"]
}
res = requests.post(f"{BASE}/predict", json=payload_lung)
print(f"Status: {res.status_code}")
print(f"Disease: {res.json().get('predicted_disease')}, Risk: {res.json().get('risk_level')}")

print("\n5. Testing Insurance Cost Estimation:")
payload_ins = {
    "user_id": USER_ID,
    "prediction_type": "insurance",
    "age": 45,
    "gender": "Male",
    "bmi": 29.0,
    "children": 2,
    "smoker": "yes",
    "region": "northwest"
}
res = requests.post(f"{BASE}/predict", json=payload_ins)
print(f"Status: {res.status_code}")
print(f"Disease: {res.json().get('predicted_disease')}, Cost: ${res.json().get('estimated_cost')}")

print("\n6. Checking Prediction History:")
res = requests.get(f"{BASE}/history/{USER_ID}")
print(f"Status: {res.status_code}, History records count: {len(res.json())}")
if len(res.json()) > 0:
    print(f"Latest logged record: {res.json()[0]['predicted_disease']} ({res.json()[0]['created_at']})")
