import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routers import ads, auth, chat, payments
from app.container import Container, build_container
from app.core.config import Settings, get_settings
from app.core.exceptions import MarketplaceError
from app.db.opensearch import create_client, ensure_indices
from app.services.embedding import build_embedder
from app.services.seed import seed_demo_data

logger = logging.getLogger(__name__)
API_PREFIX = "/api/v1"


def create_app(container: Container | None = None, settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if container is None:
            client = create_client(settings)
            ensure_indices(client, settings)
            app.state.container = build_container(settings, client, build_embedder(settings))
            if settings.seed_demo_data:
                c = app.state.container
                seed_demo_data(c.users, c.ads_repo, c.embedder)
        else:
            app.state.container = container
        yield

    app = FastAPI(title="Askzo API", version="1.0.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.exception_handler(MarketplaceError)
    async def marketplace_error_handler(_: Request, exc: MarketplaceError) -> JSONResponse:
        headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
        return JSONResponse({"detail": exc.message}, status_code=exc.status_code, headers=headers)

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    for router in (auth.router, ads.router, payments.router, chat.router):
        app.include_router(router, prefix=API_PREFIX) 
    return app


app = create_app()
