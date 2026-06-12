from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from loguru import logger

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handles standard HTTP exceptions gracefully."""
    logger.warning(f"HTTPException: {exc.detail} on {request.method} {request.url.path}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code},
    )

async def global_exception_handler(request: Request, exc: Exception):
    """Fallback handler for unhandled exceptions (Prevents stack trace leaks)."""
    logger.exception(f"Unhandled Exception on {request.method} {request.url.path}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal Server Error", "status_code": 500},
    )
