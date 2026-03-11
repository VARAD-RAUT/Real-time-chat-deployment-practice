import logging
from datetime import datetime
from starlette.requests import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("chat.middleware")


class RequestLogger(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        ts = datetime.utcnow().isoformat() + "Z"
        logger.info(f"[{ts}] {request.method} {request.url.path}")
        response = await call_next(request)
        return response
