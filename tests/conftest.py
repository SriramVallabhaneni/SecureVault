import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

SQLITE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLITE_URL, connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(bind=engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture
def auth_client(client):
    client.post("/auth/register", json={
        "email": "test@test.com",
        "password": "testpass123"
    })

    resp = client.post("/auth/login", data={
        "username": "test@test.com",
        "password": "testpass123"
    })

    token = resp.json()["access_token"]
    client.headers.update({"Authorization": f"Bearer {token}"})

    return client