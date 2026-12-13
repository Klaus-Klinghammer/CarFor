from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from carfor.catalog import load_catalog
from carfor.db import engine

app = FastAPI(title="CarFor", version="0.1.0-dev")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


@app.get("/", response_class=HTMLResponse)
def home(request: Request, make: str = "", model: str = "", vehicle_id: Optional[int] = None):
    with engine.connect() as connection:
        catalog = load_catalog(connection, make, model, vehicle_id)
    return templates.TemplateResponse(request=request, name="index.html", context=catalog)


@app.get("/health")
def health():
    try:
        with engine.connect() as connection:
            revision = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
    except SQLAlchemyError as error:
        raise HTTPException(503, "База данных не готова") from error
    return {"status": "ok", "database_revision": revision}
