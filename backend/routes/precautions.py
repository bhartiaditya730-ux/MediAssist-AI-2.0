"""
Health Precautions Routes Module

This file handles health precaution endpoints:
- Fetching general precautions
- Filtering by category

How it works:
1. User sends optional category filter parameter
2. Backend queries health_precautions table in MySQL
3. Results are returned for display
"""

from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from backend.database import execute_query
from backend.models import PrecautionInfo

# Create router for precautions endpoints
router = APIRouter()


@router.get("/search", response_model=List[PrecautionInfo])
async def search_precautions(category: Optional[str] = None):
    """
    Search for health precautions.

    Args:
        category: Filter by category (optional)

    Returns:
        List of precautions
    """
    if category and category != "All":
        query = """
        SELECT precaution_id, title, category, description, details
        FROM health_precautions
        WHERE category = %s
        """
        precautions = execute_query(query, (category,))
    else:
        query = """
        SELECT precaution_id, title, category, description, details
        FROM health_precautions
        """
        precautions = execute_query(query)

    return precautions