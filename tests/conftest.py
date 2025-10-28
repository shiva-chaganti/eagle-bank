import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from database import create_db_and_tables, get_engine
from main import app
from model import User
from services.auth import get_password_hash


@pytest.fixture
def test_db():
    create_db_and_tables()
    test_user = User(
        email="testuser@example.com",
        full_name="Test User",
        password_hash=get_password_hash("testpassword"),
    )
    other_user = User(
        email="otheruser@example.com",
        full_name="Other User",
        password_hash=get_password_hash("otherpassword"),
    )
    with Session(get_engine()) as session:
        # Pre-create a test user
        if not session.get(User, test_user.email):
            session.add(test_user)
            session.commit()
        if not session.get(User, other_user.email):
            session.add(other_user)
            session.commit()
            yield session
        yield session


@pytest.fixture
def api_client():
    """Fixture to provide a FastAPI TestClient."""
    return TestClient(app)
