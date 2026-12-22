"""Application factory. Routers are added here as modules are built."""
import os
import sqlite3

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import access, ui
from .actions import repository as action_repo
from .actions import web as action_web
from .incident_view import web as view_web
from .access.web import SignInRequired
from .db import connect
from .incidents import repository as incident_repo
from .incidents import web as incident_web
from .review import repository as review_repo
from .review import web as review_web
from .timeline import repository as timeline_repo
from .timeline import web as timeline_web

# Defence in depth on top of output escaping (XC-14). No inline script or style is used.
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    "Content-Security-Policy": ("default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; "
                                "form-action 'self'; frame-ancestors 'none'; base-uri 'none'"),
}


def create_app(db_path: str | None = None) -> FastAPI:
    app = FastAPI(title="IncidentFlow")
    app.state.db_path = db_path or os.environ.get("INCIDENTFLOW_DB", "incidentflow.db")
    conn = connect(app.state.db_path)
    access.init_schema(conn)          # people first: incidents and timeline refer to them
    incident_repo.init_schema(conn)
    timeline_repo.init_schema(conn)
    action_repo.init_schema(conn)
    review_repo.init_schema(conn)
    conn.close()

    def draft(request):               # text the person typed, kept by access.web.draft_dep
        return getattr(request.state, "draft", None) or {}

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request, exc):   # readable, escaped message instead of raw JSON
        return ui.error_html(exc.status_code, exc.detail, draft=draft(request),
                             signin=isinstance(exc, SignInRequired))

    @app.exception_handler(RequestValidationError)
    async def bad_request(request, exc):
        if any(e.get("loc", [None])[0] == "path" for e in exc.errors()):
            return ui.error_html(404, "not found")
        return ui.error_html(400, "the request was not valid", draft=draft(request))

    @app.exception_handler(OverflowError)
    async def number_too_large(request, exc):   # an id too big for the database can name nothing (IV-S04)
        return ui.error_html(404, "not found")

    @app.exception_handler(sqlite3.OperationalError)
    async def database_error(request, exc):
        if "locked" in str(exc).lower():
            return ui.error_html(503, "The system is busy and nothing was saved. Please try again.",
                                 draft=draft(request))
        return ui.error_html(500, "Something went wrong and nothing was saved.", draft=draft(request))

    @app.middleware("http")
    async def security_headers(request, call_next):
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response

    app.include_router(access.router)
    app.include_router(ui.router)
    app.include_router(incident_web.router)
    app.include_router(timeline_web.router)
    app.include_router(action_web.router)
    app.include_router(view_web.router)
    app.include_router(review_web.router)
    return app
