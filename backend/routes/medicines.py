"""
Medicine Information Routes Module

This file handles medicine information endpoints:
- Searching medicines by name
- Retrieving medicine details

How it works:
1. User sends medicine name search parameter
2. Backend queries medicine_information table in MySQL
3. Results are returned to frontend for educational display

Note: This is educational information only. No prescriptions or dosages.
"""

from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from backend.database import execute_query
from backend.models import MedicineInfo

# Create router for medicine endpoints
router = APIRouter()


@router.get("/search", response_model=List[MedicineInfo])
async def search_medicines(medicine_name: Optional[str] = None):
    """
    Search for medicines by name.

    Args:
        medicine_name: Medicine name to search (optional)

    Returns:
        List of medicines matching the search
    """
    if medicine_name:
        query = """
        SELECT medicine_id, medicine_name, purpose, general_info, warnings
        FROM medicine_information
        WHERE medicine_name LIKE %s
        """
        medicines = execute_query(query, (f"%{medicine_name}%",))
    else:
        query = """
        SELECT medicine_id, medicine_name, purpose, general_info, warnings
        FROM medicine_information
        """
        medicines = execute_query(query)

    return medicines