from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.api_router import api_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.middleware import RequestLoggingMiddleware
from app.core.exceptions import http_exception_handler, global_exception_handler
from loguru import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for the FastAPI application.
    Executes startup logic before receiving requests, and shutdown logic after.
    """
    setup_logging()
    logger.info("Starting up Resume Screening API...")
    
    yield
    
    logger.info("Shutting down Resume Screening API...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise-grade API for AI-Powered Resume Screening and Recruitment Assistant System",
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 1. CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Custom Logging Middleware
app.add_middleware(RequestLoggingMiddleware)

# 3. Global Exception Handlers
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# 4. API Router Registration
app.include_router(api_router, prefix=settings.API_V1_STR)

# 5. Health Check Endpoint
@app.get("/health", tags=["system"])
async def health_check():
    """
    Health check endpoint for Kubernetes/Docker load balancers.
    """
    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT,
        "version": settings.VERSION
    }
