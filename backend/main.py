"""
Main FastAPI Application Entry Point

Connects all modular API routes, configures environment-driven CORS, security headers,
process-local rate limiting, safe exception handling, readiness checks, and lifespan hooks.
"""

from collections import defaultdict, deque
from contextlib import asynccontextmanager
import os
import time
from typing import Deque, Dict

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from backend.config import (
    get_app_env,
    get_cors_origins,
    is_api_docs_enabled,
    is_debug_enabled,
    setup_logging,
    validate_production_config,
)
from backend.database import execute_query
from backend.routes import (
    admin,
    blood_cell_advanced,
    chatbot,
    consent,
    dnn_experiments,
    doctor,
    health,
    hospitals,
    medical_nlp,
    medicines,
    ml_comparison,
    precautions,
    prediction,
    transformer_nlp,
    users,
    wellness,
    xai,
)

logger = setup_logging()

_RATE_LIMIT_ENABLED = (os.getenv("RATE_LIMIT_ENABLED") or "true").strip().lower() in ("1", "true", "yes")
_RATE_LIMIT_AUTH_PER_MIN = int(os.getenv("RATE_LIMIT_AUTH_PER_MIN", "120"))
_RATE_LIMIT_API_PER_MIN = int(os.getenv("RATE_LIMIT_API_PER_MIN", "600"))
# Note: Process-local sliding-window limiter; use an external reverse proxy/Redis in multi-worker clusters.
_RATE_BUCKETS: Dict[str, Deque[float]] = defaultdict(deque)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Validate runtime config and warm up RAG assets on startup; log cleanly on shutdown."""
    validate_production_config()
    logger.info("Starting MediAssist AI backend (env=%s, debug=%s)", get_app_env(), is_debug_enabled())
    try:
        from backend.services.rag_service import is_vectorstore_ready
        from backend.services.embedding_service import get_embedding_model

        if is_vectorstore_ready():
            get_embedding_model()
    except Exception as exc:
        logger.warning("RAG warmup skipped during startup: %s", type(exc).__name__)
    yield
    logger.info("Shutting down MediAssist AI backend cleanly.")


_docs_enabled = is_api_docs_enabled()

app = FastAPI(
    title="AI-Based Healthcare Assistance System",
    description="Backend API for healthcare assistance and disease prediction system",
    version="1.0.0",
    docs_url="/api/docs" if _docs_enabled else None,
    redoc_url="/api/redoc" if _docs_enabled else None,
    openapi_url="/openapi.json" if _docs_enabled else None,
    debug=is_debug_enabled(),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "X-Requested-With"],
)


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    """Apply process-local rate limiting and defensive HTTP security headers."""
    path = request.url.path
    if _RATE_LIMIT_ENABLED and path.startswith("/api/") and path not in ("/api/health", "/api/ready"):
        client_ip = request.client.host if request.client else "unknown"
        is_auth = path in ("/api/users/login", "/api/users/register")
        limit = _RATE_LIMIT_AUTH_PER_MIN if is_auth else _RATE_LIMIT_API_PER_MIN
        bucket_key = f"{client_ip}:{'auth' if is_auth else 'api'}"
        now = time.monotonic()
        bucket = _RATE_BUCKETS[bucket_key]
        while bucket and now - bucket[0] > 60.0:
            bucket.popleft()
        if len(bucket) >= limit:
            logger.warning("Rate limit exceeded for %s on %s", bucket_key, path)
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Too many requests. Please wait a moment and try again."},
            )
        bucket.append(now)

    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    if path.startswith("/api/"):
        response.headers.setdefault("Cache-Control", "no-store")
    if response.status_code >= 500:
        logger.error("Server error %s on %s %s", response.status_code, request.method, path)
    return response


@app.exception_handler(RequestValidationError)
async def safe_validation_exception_handler(_request: Request, exc: RequestValidationError):
    """Return HTTP 422 cleanly even when validation errors contain non-UTF-8 binary bytes."""
    sanitized = jsonable_encoder(
        exc.errors(),
        custom_encoder={bytes: lambda b: f"<{len(b)} bytes>"},
    )
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, content={"detail": sanitized})


@app.exception_handler(Exception)
async def safe_global_exception_handler(request: Request, exc: Exception):
    """Prevent internal stack traces or database credentials from leaking in 500 responses."""
    logger.exception("Unhandled exception on %s %s: %s", request.method, request.url.path, type(exc).__name__)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error. Please try again later."},
    )


# Include all route modules with distinct modular prefixes matching the frontend
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(health.router, prefix="/api/health", tags=["Health"])
app.include_router(prediction.router, prefix="/api/prediction", tags=["Prediction"])
app.include_router(medicines.router, prefix="/api/medicines", tags=["Medicines"])
app.include_router(precautions.router, prefix="/api/precautions", tags=["Precautions"])
app.include_router(wellness.router, prefix="/api/wellness", tags=["Wellness"])
app.include_router(hospitals.router, prefix="/api/hospitals", tags=["Hospitals"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["AI Chatbot"])
app.include_router(ml_comparison.router, prefix="/api/ml-comparison", tags=["ML Comparison"])
app.include_router(doctor.router, prefix="/api/doctor", tags=["Doctor Portal"])
app.include_router(consent.router, prefix="/api/patient", tags=["Patient Consent"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin Portal"])
app.include_router(dnn_experiments.router, prefix="/api/dnn", tags=["PyTorch DNN Experiments"])
app.include_router(medical_nlp.router, prefix="/api/medical-nlp", tags=["Medical NLP"])
app.include_router(xai.router, prefix="/api/xai", tags=["Explainable AI"])
app.include_router(transformer_nlp.router, prefix="/api/transformer-nlp", tags=["Transformer NLP"])
app.include_router(blood_cell_advanced.router, prefix="/api/blood-cell-advanced", tags=["Advanced Blood Cell CNN & Grad-CAM"])


@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "message": "Welcome to the Healthcare Assistance System API",
        "version": "1.0.0",
        "docs": "/api/docs" if _docs_enabled else None,
        "status": "running",
    }


@app.get("/api/health")
async def health_check():
    """Liveness health check endpoint (backward compatible)."""
    return {"status": "healthy", "service": "backend"}


@app.get("/api/ready")
async def readiness_check():
    """Readiness probe verifying MySQL connectivity without exposing credentials."""
    try:
        rows = execute_query("SELECT 1 AS ok")
        db_ok = bool(rows and rows[0].get("ok") == 1)
    except Exception:
        db_ok = False
    if not db_ok:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "not_ready", "database": "unavailable"},
        )
    return {"status": "ready", "database": "connected", "env": get_app_env()}


if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=not (get_app_env() == "production"),
        access_log=True,
    )
