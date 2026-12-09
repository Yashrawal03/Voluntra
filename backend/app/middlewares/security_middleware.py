"""
Security Headers & Rate Limiting Middleware — Phase 12 Security Hardening.

Provides:
1. SecurityHeadersMiddleware: Sets production HTTP security headers (X-Frame-Options, CSP, Nosniff, Referrer-Policy).
2. RateLimiterMiddleware: Protects sensitive endpoints (Auth, AI) from brute-force & denial of service attacks.
"""

import time
from collections import defaultdict
from collections.abc import Callable

import structlog
from fastapi import status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

logger = structlog.get_logger(__name__)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Applies strict HTTP security headers to all responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none';"
        response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        return response


class RateLimiterMiddleware(BaseHTTPMiddleware):
    """In-memory sliding window rate limiter for high-risk auth & AI endpoints."""

    def __init__(self, app: Callable, requests_per_minute: int = 100) -> None:
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self._ip_history: dict[str, list[float]] = defaultdict(list)
        # Register this instance globally so tests can reset it between runs
        global _rate_limiter_instance
        _rate_limiter_instance = self

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"

        # Apply rate limiting to sensitive routes (Auth login/register and AI endpoints)
        is_sensitive_path = path.startswith("/api/v1/auth/login") or path.startswith("/api/v1/auth/register") or path.startswith("/api/v1/ai/")

        if is_sensitive_path:
            now = time.time()
            window_start = now - 60.0

            timestamps = [t for t in self._ip_history[client_ip] if t > window_start]
            self._ip_history[client_ip] = timestamps

            if len(timestamps) >= self.requests_per_minute:
                logger.warning(
                    "rate_limit_exceeded",
                    client_ip=client_ip,
                    path=path,
                    request_count=len(timestamps),
                )
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "success": False,
                        "data": None,
                        "message": None,
                        "meta": None,
                        "error": {
                            "code": "RATE_LIMIT_EXCEEDED",
                            "message": "Too many requests. Please slow down and try again shortly.",
                            "details": None,
                        },
                    },
                )

            self._ip_history[client_ip].append(now)

        return await call_next(request)


# Module-level reference to the active rate limiter instance.
# Set in RateLimiterMiddleware.__init__() so tests can reset it between runs.
_rate_limiter_instance: RateLimiterMiddleware | None = None


def reset_rate_limiter() -> None:
    """Clear the in-memory rate limiter state. Call between tests to prevent cross-test pollution."""
    global _rate_limiter_instance
    if _rate_limiter_instance is not None:
        _rate_limiter_instance._ip_history.clear()
