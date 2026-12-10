"""
Wellness Guidance Routes Module

This file handles wellness guidance endpoints:
- Fetching wellness tips
- Filtering by category

How it works:
1. User sends optional category filter parameter
2. Backend queries wellness_guidance table in MySQL
3. Results are returned for display
"""

from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from backend.database import execute_query
from backend.models import WellnessInfo

# Create router for wellness endpoints
router = APIRouter()


@router.get("/search", response_model=List[WellnessInfo])
async def search_wellness(category: Optional[str] = None):
    """
    Search for wellness guidance.

    Args:
        category: Filter by category (optional)

    Returns:
        List of wellness tips
    """
    if category and category != "All":
        query = """
        SELECT wellness_id, title, category, description, tips
        FROM wellness_guidance
        WHERE category = %s
        """
        wellness_items = execute_query(query, (category,))
    else:
        query = """
        SELECT wellness_id, title, category, description, tips
        FROM wellness_guidance
        """
        wellness_items = execute_query(query)

    return wellness_items