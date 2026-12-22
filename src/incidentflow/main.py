"""Application factory. Other modules' routers are added here as they are built."""
import os

from fastapi import FastAPI

from . import access
from .db import connect


def create_app(db_path: str | None = None) -> FastAPI:
    app = FastAPI(title="IncidentFlow")
    app.state.db_path = db_path or os.environ.get("INCIDENTFLOW_DB", "incidentflow.db")
    conn = connect(app.state.db_path)
    access.init_schema(conn)
    conn.close()
    app.include_router(access.router)
    return app
