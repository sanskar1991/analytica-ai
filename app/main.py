from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.chat import router as chat_router
from app.api.routes.charts import router as charts_router
from app.api.routes.datasets import router as datasets_router
from app.api.routes.health import router as health_router
from app.api.routes.root import router as root_router

from app.core.loggings import configure_logging, get_logger
from app.core.settings import get_settings
from app.db import init_db

logger = get_logger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Upload a dataset and chat with it using free/local LLMs (Ollama).",
    )

    # CORS: keep permissive in dev; tighten in prod
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.env == "dev" else [],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(health_router)
    app.include_router(datasets_router)
    app.include_router(chat_router)
    app.include_router(charts_router)
    app.include_router(root_router)

    @app.on_event("startup")
    def _startup() -> None:
        configure_logging()
        init_db()  # ensures SQLite tables exist
        logger.info("Started %s (env=%s)", settings.app_name, settings.env)

    @app.on_event("shutdown")
    def _shutdown() -> None:
        logger.info("Shutting down %s", settings.app_name)

    return app


app = create_app()
