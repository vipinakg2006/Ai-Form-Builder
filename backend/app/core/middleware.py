"""
Lightweight middleware that does not require Redis.

For production with multiple workers, swap _store with a Redis-backed
implementation (e.g. fastapi-limiter or slowapi with a Redis backend).
"""
from __future__ import annotations

import time
import uuid
from collections import defaultdict, deque
from threading import Lock

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Sliding-window per-IP rate limiter (in-process).

    Not suitable for multi-process / multi-server deployments without a shared
    store.  Replace with slowapi + Redis in production.
    """

    def __init__(self, app, *, requests: int, window_seconds: int) -> None:
        super().__init__(app)
        self._requests = requests
        self._window = window_seconds
        self._store: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _get_ip(self, request: Request) -> str:
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Only rate-limit the generate endpoint
        if request.url.path == "/api/v1/generate-form" and request.method == "POST":
            ip = self._get_ip(request)
            now = time.monotonic()
            cutoff = now - self._window

            with self._lock:
                window = self._store[ip]
                while window and window[0] < cutoff:
                    window.popleft()
                if len(window) >= self._requests:
                    retry_after = int(self._window - (now - window[0])) + 1
                    return Response(
                        content='{"error":{"code":"RATE_LIMITED","message":"Too many requests. Please slow down."}}',
                        status_code=429,
                        media_type="application/json",
                        headers={"Retry-After": str(retry_after)},
                    )
                window.append(now)

        response = await call_next(request)
        return response


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Inject a unique X-Request-ID header into every response."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response