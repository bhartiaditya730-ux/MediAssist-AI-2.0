"""
Pydantic Models Module

This file defines Pydantic models for data validation.
Pydantic models ensure that data sent to and received from
the API follows a specific structure.

How it works:
1. Each model defines required fields and their types
2. FastAPI automatically validates incoming data against these models
3. If data doesn't match, FastAPI returns an error
4. These models are used for request and response bodies
"""

from pydantic import BaseModel, EmailStr, field_validator
from typing import List, Optional, Dict, Any


# ============ User Models ============

class UserRegister(BaseModel):
    """Model for user registration data."""
    name: str
    email: EmailStr
    password: str

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, v: Any) -> Any:
        return v.strip().lower() if isinstance(v, str) else v


class UserLogin(BaseModel):
    """Model for user login credentials."""
    email: EmailStr
    password: str

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, v: Any) -> Any:
        return v.strip().lower() if isinstance(v, str) else v


class UserResponse(BaseModel):
    """Model for user data returned by API."""
    user_id: int
    name: str
    email: str
    created_at: str


# ============ Health Information Models ============

class HealthRecord(BaseModel):
    """Model for health information data."""
    user_id: int
    age: int
    gender: str
    symptoms: List[str]
    duration: str
    severity: str
    medical_history: Optional[str] = ""
    current_medications: Optional[str] = ""
    smoking: Optional[str] = ""
    alcohol: Optional[str] = ""
    exercise: Optional[str] = ""
    diet: Optional[str] = ""


class HealthRecordResponse(BaseModel):
    """Model for health record data returned by API."""
    record_id: int
    user_id: int
    age: int
    gender: str
    symptoms: List[str]
    duration: str
    severity: str
    medical_history: Optional[str] = ""
    current_medications: Optional[str] = ""
    smoking: Optional[str] = ""
    alcohol: Optional[str] = ""
    exercise: Optional[str] = ""
    diet: Optional[str] = ""
    created_at: str


# ============ Disease Prediction Models ============

class PredictionRequest(BaseModel):
    """Model for disease prediction request."""
    user_id: int
    prediction_type: str  # "heart_disease", "diabetes", "liver_disease", "kidney_disease", "nhanes_cardiometabolic", "obesity", "blood_cell_cancer"
    model_choice: Optional[str] = "combined"  # For heart_disease: "combined" or "cleveland"
    features: Optional[Dict[str, Any]] = None  # Exact model feature contract dictionary
    symptoms: Optional[List[str]] = []
    notes: Optional[str] = ""


class PredictionResponse(BaseModel):
    """Model for disease prediction response."""
    user_id: int
    predicted_disease: str
    confidence: float  # Predicted probability percentage (0-100) for UI compatibility
    probability_score: float  # Statistical probability [0.0 - 1.0]
    risk_info: str
    information: str
    model_connected: bool
    model_version: Optional[str] = ""
    risk_level: Optional[str] = "Low"  # "Low", "Moderate", "High"
    recommendations: Optional[List[str]] = []
    disclaimer: Optional[str] = (
        "Educational and decision-support estimation only. Not a clinical diagnosis, "
        "medical confirmation, or treatment plan."
    )


# ============ Medicine Models ============

class MedicineInfo(BaseModel):
    """Model for medicine information."""
    medicine_id: int
    medicine_name: str
    purpose: str
    general_info: Optional[str] = ""
    warnings: Optional[str] = ""


# ============ Precautions Models ============

class PrecautionInfo(BaseModel):
    """Model for health precaution information."""
    precaution_id: int
    title: str
    category: str
    description: str
    details: Optional[str] = ""


# ============ Wellness Models ============

class WellnessInfo(BaseModel):
    """Model for wellness guidance information."""
    wellness_id: int
    title: str
    category: str
    description: str
    tips: Optional[str] = ""


# ============ Hospital Models ============

class HospitalInfo(BaseModel):
    """Model for hospital information (backward-compatible + Smart Hospital Finder fields)."""
    hospital_id: int
    name: str
    address: str
    city: str
    contact: Optional[str] = ""
    email: Optional[str] = ""
    website: Optional[str] = ""
    specialties: Optional[str] = ""
    area: Optional[str] = ""
    state: Optional[str] = ""
    pin_code: Optional[str] = ""
    emergency_services: Optional[bool] = None
    rating: Optional[float] = None
    rating_is_demo: Optional[bool] = True
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    hospital_type: Optional[str] = ""
    services: Optional[str] = ""
    facilities: Optional[str] = ""
    is_demo: Optional[bool] = True
    verification_status: Optional[str] = "demo_unverified"
    source_name: Optional[str] = ""
    source_url: Optional[str] = ""
    distance_km: Optional[float] = None


# ============ Prediction History Models ============

class PredictionHistory(BaseModel):
    """Model for prediction history entry."""
    history_id: int
    user_id: int
    predicted_disease: Optional[str] = "Unknown"
    confidence: Optional[float] = 0.0
    symptoms: List[str]
    risk_info: Optional[str] = ""
    created_at: str
