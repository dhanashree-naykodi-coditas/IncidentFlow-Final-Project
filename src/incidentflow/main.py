"""Application factory. Routers are added here as modules are built."""
import os

from fastapi import FastAPI
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import access, ui
from .db import connect
from .incidents import repository as incident_repo
from .incidents import web as incident_web
from .timeline import repository as timeline_repo
from .timeline import web as timeline_web


def create_app(db_path: str | None = None) -> FastAPI:
    app = FastAPI(title="IncidentFlow")
    app.state.db_path = db_path or os.environ.get("INCIDENTFLOW_DB", "incidentflow.db")
    conn = connect(app.state.db_path)
    access.init_schema(conn)          # people first: incidents and timeline refer to them
    incident_repo.init_schema(conn)
    timeline_repo.init_schema(conn)
    conn.close()

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request, exc):   # readable, escaped message instead of raw JSON
        return ui.error_html(exc.status_code, exc.detail)

    app.include_router(access.router)
    app.include_router(incident_web.router)
    app.include_router(timeline_web.router)
    return app
