from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy import Engine, text
from sqlalchemy.exc import DBAPIError, TimeoutError

from geoapi.database import make_engine
from geoapi.models import Overlap, OverlapParams, Page, PageParams, Zone, page_of
from geoapi.queries import LIST_ZONES, OVERLAPS


def create_app(engine: Engine | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        database = engine if engine is not None else make_engine()
        app.state.database = database
        try:
            yield
        finally:
            if engine is None:
                database.dispose()

    app = FastAPI(
        title="Geospatial Data API",
        version="0.1.0",
        description="Read-only overlap queries for synthetic zones near Taiwan.",
        lifespan=lifespan,
    )

    async def database_unavailable(_request: Request, _error: Exception) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": "Database unavailable"})

    app.add_exception_handler(DBAPIError, database_unavailable)
    app.add_exception_handler(TimeoutError, database_unavailable)

    @app.get("/healthz", include_in_schema=False)
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz", tags=["Health"])
    def ready(request: Request) -> dict[str, str]:
        with request.app.state.database.connect() as conn:
            seeded = conn.scalar(text("SELECT EXISTS (SELECT 1 FROM zones)"))
        if not seeded:
            raise HTTPException(503, "Load demo zones before using the API")
        return {"status": "ready"}

    @app.get("/v1/zones", tags=["Zones"])
    def zones(params: Annotated[PageParams, Query()], request: Request) -> Page[Zone]:
        with request.app.state.database.connect() as conn:
            rows = conn.execute(
                LIST_ZONES, {"after_id": params.after_id, "page_size": params.limit + 1}
            ).mappings()
            return page_of([Zone(**row) for row in rows], params.limit)

    @app.get("/v1/overlaps", tags=["Zones"])
    def overlaps(params: Annotated[OverlapParams, Query()], request: Request) -> Page[Overlap]:
        values = params.model_dump(exclude={"limit"}) | {"page_size": params.limit + 1}
        with request.app.state.database.connect() as conn:
            rows = conn.execute(OVERLAPS, values).mappings()
            return page_of([Overlap(**row) for row in rows], params.limit)

    return app


app = create_app()
