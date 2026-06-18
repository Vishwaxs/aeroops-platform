"""Application factory and ASGI entrypoint.

Wires together configuration, logging, metrics, CORS, the domain-error handler, the v1
router, and operational endpoints (``/health``, ``/metrics``). ``uvicorn app.main:app``.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlmodel import Session

from app import __version__
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.exceptions import DomainError
from app.core.logging import configure_logging, get_logger
from app.core.metrics import PrometheusMiddleware, metrics_endpoint
from app.db.seed import seed_demo
from app.db.session import engine, get_session, init_db
from app.schemas.common import HealthResponse
from app.services.cache import cache_status

settings = get_settings()
log = get_logger("main")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if settings.auto_create_tables:
        init_db()
    if settings.seed_on_startup:
        with Session(engine) as session:
            seed_demo(session)
    log.info("startup_complete", environment=settings.environment, version=__version__)
    yield
    log.info("shutdown_complete")


def create_app() -> FastAPI:
    configure_logging(settings)

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        summary="Flight operations, crew, and booking API for an airline ops platform.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(PrometheusMiddleware)

    @app.exception_handler(DomainError)
    async def _domain_error_handler(_request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.get("/", tags=["meta"])
    def root() -> dict[str, str]:
        return {"name": settings.app_name, "version": __version__, "docs": "/docs"}

    @app.get("/health", response_model=HealthResponse, tags=["meta"])
    def health(session: Session = Depends(get_session)) -> HealthResponse:
        database = "ok"
        try:
            session.execute(text("SELECT 1"))
        except Exception:  # noqa: BLE001 — health must report, not raise
            database = "error"
        return HealthResponse(
            status="ok" if database == "ok" else "degraded",
            version=__version__,
            environment=settings.environment,
            database=database,
            cache=cache_status(),
        )

    @app.get("/metrics", tags=["meta"], include_in_schema=False)
    def metrics():
        return metrics_endpoint()

    return app


app = create_app()
