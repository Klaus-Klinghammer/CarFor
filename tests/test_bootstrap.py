from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, text

from carfor import main


@pytest.fixture
def database(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("CARFOR_DB_PATH", str(path))
    engine = create_engine(main.engine.url.set(database=str(path)))
    monkeypatch.setattr(main, "engine", engine)
    yield engine
    engine.dispose()


@pytest.fixture
def client(database):
    command.upgrade(Config("alembic.ini"), "head")
    return TestClient(main.app)


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Каталог автомобилей" in response.text
    assert "Mazda" in response.text


def test_health_tracks_migration(database):
    client = TestClient(main.app)
    config = Config("alembic.ini")
    assert client.get("/health").status_code == 503
    command.upgrade(config, "0001")
    command.upgrade(config, "head")
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database_revision": "0002"}
    command.downgrade(config, "base")
    assert client.get("/health").status_code == 503
    command.upgrade(config, "head")
    with database.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM vehicle")) == 2


def test_select_model(client):
    assert "MX-5 Miata" in client.get("/", params={"make": "Mazda"}).text
    response = client.get("/", params={"make": "Mazda", "model": "MX-5 Miata"})
    assert "МКПП-6 · 1061.9 кг" in response.text
    assert "АКПП-6 · 1090.0 кг" in response.text
    assert "<article>" not in response.text


@pytest.mark.parametrize("vehicle_id, gearbox, mass, final_drive", [
    (1, "МКПП-6", "1061.9 кг", "2.866"),
    (2, "АКПП-6", "1090.0 кг", "3.583"),
])
def test_variant_card(client, vehicle_id, gearbox, mass, final_drive):
    params = {"make": "Mazda", "model": "MX-5 Miata", "vehicle_id": vehicle_id}
    response = client.get("/", params=params)
    assert response.status_code == 200
    card = response.text.split("<article>")[1]
    for expected in [gearbox, mass, final_drive, "135.0 кВт", "mazdausa.com", "Оценки для расчёта"]:
        assert expected in card


def test_variant_must_match_model(client):
    params = {"make": "Mazda", "model": "Другая модель", "vehicle_id": 1}
    assert client.get("/", params=params).status_code == 404
