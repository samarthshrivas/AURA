"""HTTP middleware binding trace IDs to structured logs and responses."""

import time
import uuid

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.core.logging import bind_context, get_logger

logger = get_logger("aura.http")


class TraceMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        trace_id = request.headers.get("x-trace-id") or str(uuid.uuid4())
        with bind_context(trace_id=trace_id):
            started = time.monotonic()
            response = await call_next(request)
            duration_ms = int((time.monotonic() - started) * 1000)
            response.headers["X-Trace-ID"] = trace_id
            logger.info(
                "request method=%s path=%s status=%s duration_ms=%s",
                request.method,
                request.url.path,
                response.status_code,
                duration_ms,
            )
            return response
