"""
Schema Module

This file defines additional data schemas for the API.
It separates data models from business logic for better organization.

How it works:
1. Schemas define the structure of data exchanged with the API
2. They are used for request validation and response formatting
3. They help maintain consistent data structures across the application
"""

from typing import List, Optional
from pydantic import BaseModel


class HealthRecordCreate(BaseModel):
    """Schema for creating a health record."""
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


class PredictionCreate(BaseModel):
    """Schema for creating a prediction record."""
    user_id: int
    predicted_disease: str
    confidence: float
    symptoms: List[str]
    risk_info: Optional[str] = ""
    information: Optional[str] = ""


class HospitalSearch(BaseModel):
    """Schema for hospital search parameters."""
    city: Optional[str] = None
    area: Optional[str] = None
    pin_code: Optional[str] = None
    specialty: Optional[str] = None