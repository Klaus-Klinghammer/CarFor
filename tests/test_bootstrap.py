from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from carfor import main


def test_home():
    response = TestClient(main.app).get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Сравнение разгона" in response.text


def test_health_tracks_migration(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("CARFOR_DB_PATH", str(path))
    engine = create_engine(main.engine.url.set(database=str(path)))
    monkeypatch.setattr(main, "engine", engine)
    client = TestClient(main.app)
    config = Config("alembic.ini")
    try:
        assert client.get("/health").status_code == 503
        command.upgrade(config, "head")
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "database_revision": "0002"}
        command.downgrade(config, "base")
        assert client.get("/health").status_code == 503
    finally:
        engine.dispose()
