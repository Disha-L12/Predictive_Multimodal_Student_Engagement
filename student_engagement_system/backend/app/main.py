"""
FastAPI application factory for the Student Engagement Monitoring System.
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend.app.core.config import get_settings
from backend.app.routers import health
from backend.app.routers import face_authentication
from backend.app.services.database import close_database_connection
from utils.logger import get_logger

logger = get_logger(__name__)


def create_app() -> FastAPI:
    """Build and configure the FastAPI application instance.

    Future phases register additional routers here (authentication,
    emotion, engagement, dashboard, ...) following the same pattern as
    `health`.

    Returns:
        A fully configured FastAPI app.
    """
    settings = get_settings()
    app = FastAPI(
        title="Student Engagement Monitoring System",
        description="Predictive Multimodal Student Engagement and Cognitive Monitoring System API",
        version="0.1.0-phase1",
        debug=settings.app_debug,
    )

    app.include_router(health.router)
    app.include_router(face_authentication.router)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """Catch-all handler so an unexpected error never leaks a raw traceback."""
        logger.exception(f"Unhandled exception on {request.method} {request.url.path}: {exc}")
        return JSONResponse(status_code=500, content={"detail": "Internal server error."})

    @app.on_event("shutdown")
    async def on_shutdown() -> None:
        await close_database_connection()

    @app.get("/")
    async def root() -> dict:
        """Root endpoint -- simple API identity confirmation."""
        return {"service": app.title, "version": app.version, "phase": 1}

    return app


app = create_app()
