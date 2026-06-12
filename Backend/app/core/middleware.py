from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger
import time

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        client_ip = request.client.host if request.client else "Unknown"
        logger.info(f"Incoming request: {request.method} {request.url.path} from {client_ip}")
        
        try:
            response = await call_next(request)
            
            # Log response
            process_time = time.time() - start_time
            logger.info(f"Completed request: {request.method} {request.url.path} - Status: {response.status_code} - Latency: {process_time:.4f}s")
            
            return response
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(f"Failed request: {request.method} {request.url.path} - Latency: {process_time:.4f}s - Error: {str(e)}")
            raise e
