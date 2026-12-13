import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import URL


def database_url():
    path = Path(os.environ.get("CARFOR_DB_PATH", "carfor.db")).resolve()
    return URL.create("sqlite", database=str(path))


engine = create_engine(database_url())
