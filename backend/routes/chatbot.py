"""
FastAPI Chatbot Routes Module
Exposes authenticated RAG healthcare chatbot endpoints with ownership enforcement.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.services.chat_storage import (
    create_session,
    delete_session,
    get_session_messages,
    list_user_sessions,
    verify_user_exists,
)
from backend.services.chatbot_service import MAX_MESSAGE_LENGTH, get_llm_status, process_chat_message
from backend.services.rag_service import CHUNKS_PATH, is_vectorstore_ready

router = APIRouter()


class ChatRequest(BaseModel):
    user_id: int = Field(..., gt=0, description="Authenticated user ID")
    message: str = Field(..., min_length=1, max_length=MAX_MESSAGE_LENGTH, description="User healthcare question")
    session_id: Optional[int] = Field(None, gt=0, description="Existing chat session ID (optional)")


class CreateSessionRequest(BaseModel):
    user_id: int = Field(..., gt=0, description="Authenticated user ID")
    session_title: Optional[str] = Field("New Health Consultation", max_length=200)


@router.get("/health")
async def chatbot_health() -> Dict[str, Any]:
    """Report RAG vectorstore readiness and LLM provider mode."""
    llm = get_llm_status()
    kb_ready = is_vectorstore_ready()
    return {
        "status": "healthy",
        "vectorstore_ready": kb_ready,
        "vectorstore_path": "data/chatbot_vectorstore" if kb_ready else None,
        "mode": llm["mode"],
        "llm_configured": llm["llm_configured"],
        "provider": llm["provider"],
        "model": llm["model"],
    }


@router.get("/sessions")
async def get_sessions(user_id: int = Query(..., gt=0)) -> List[Dict[str, Any]]:
    """List all chat sessions belonging to the authenticated user."""
    if not verify_user_exists(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return list_user_sessions(user_id)


@router.post("/sessions", status_code=status.HTTP_201_CREATED)
async def start_session(payload: CreateSessionRequest) -> Dict[str, Any]:
    """Create a new chat session for the authenticated user."""
    if not verify_user_exists(payload.user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    sid = create_session(payload.user_id, payload.session_title or "New Health Consultation")
    return {"session_id": sid, "user_id": payload.user_id, "session_title": payload.session_title or "New Health Consultation"}


@router.get("/sessions/{session_id}")
async def get_session_history(session_id: int, user_id: int = Query(..., gt=0)) -> Dict[str, Any]:
    """Retrieve messages for a specific chat session owned by user_id."""
    if not verify_user_exists(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    messages = get_session_messages(session_id, user_id)
    if messages is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found or access denied.",
        )
    return {"session_id": session_id, "user_id": user_id, "messages": messages}


@router.delete("/sessions/{session_id}")
async def remove_session(session_id: int, user_id: int = Query(..., gt=0)) -> Dict[str, Any]:
    """Delete a chat session owned by user_id."""
    if not verify_user_exists(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    deleted = delete_session(session_id, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found or access denied.",
        )
    return {"message": "Chat session deleted.", "session_id": session_id}


@router.post("/chat")
async def chat_endpoint(payload: ChatRequest) -> Dict[str, Any]:
    """Process an authenticated user message through safety, RAG, prediction lookup, and LLM/fallback."""
    try:
        return process_chat_message(
            user_id=payload.user_id,
            message=payload.message,
            session_id=payload.session_id,
        )
    except LookupError as le:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(le))
    except PermissionError as pe:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(pe))
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(ve))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing your message.",
        )
