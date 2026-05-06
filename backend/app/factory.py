from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings
from app.core.logging import configure_logging
from app.core.middleware import RateLimitMiddleware, RequestIDMiddleware


def create_app(settings: Settings | None = None) -> FastAPI:
    from app.config import get_settings

    if settings is None:
        settings = get_settings()

    configure_logging(debug=settings.debug)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs" if settings.environment != "production" else None,
        redoc_url="/redoc" if settings.environment != "production" else None,
    )

    # ── Middleware (order matters — outermost is applied last) ────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestIDMiddleware)
    if settings.rate_limit_enabled:
        app.add_middleware(
            RateLimitMiddleware,
            requests=settings.rate_limit_requests,
            window_seconds=settings.rate_limit_window_seconds,
        )

    # ── Routes ────────────────────────────────────────────────────────────────
    from app.api.routes.forms import router as forms_router
    from app.api.routes.health import router as health_router

    app.include_router(health_router)
    app.include_router(forms_router)

    return app