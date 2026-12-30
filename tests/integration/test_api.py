from fastapi import Depends, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.connexion import get_db
from app.dependencies.auth import get_current_user
from app.main import app
from app.models.querie import Query
from app.models.user import User
from app.routers import query as query_router


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)
Base.metadata.create_all(bind=engine)


def override_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_db
client = TestClient(app)


def register(email="integration@example.com", password="secret123"):
    return client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )


def login(email="integration@example.com", password="secret123"):
    return client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )


def bearer_token(response):
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def setup_function():
    with TestingSessionLocal() as db:
        db.query(Query).delete()
        db.query(User).delete()
        db.commit()


def teardown_function():
    app.dependency_overrides.pop(get_current_user, None)


def test_registration_and_login():
    registered = register()
    assert registered.status_code == 200
    assert registered.json()["email"] == "integration@example.com"

    duplicate = register()
    assert duplicate.status_code == 409

    logged_in = login()
    assert logged_in.status_code == 200
    assert logged_in.json()["token_type"] == "bearer"


def test_bad_login_returns_401():
    register()

    response = login(password="wrong-password")

    assert response.status_code == 401


def test_protected_routes_require_token():
    assert client.get("/auth/me").status_code == 401
    assert client.get("/history/").status_code == 401
    assert client.post("/query", json={"question": "test"}).status_code == 401


def test_forbidden_response_is_returned_by_dependency_override():
    def forbidden_user():
        raise HTTPException(status_code=403, detail="Forbidden")

    app.dependency_overrides[get_current_user] = forbidden_user

    response = client.get("/auth/me")

    assert response.status_code == 403
    assert response.json()["detail"] == "Forbidden"


def test_query_history_pagination_and_isolation(monkeypatch):
    register("one@example.com")
    register("two@example.com")
    token_one = bearer_token(login("one@example.com"))
    token_two = bearer_token(login("two@example.com"))

    def persist_question(db, user_id, question):
        query = Query(user_id=user_id, question=question, answer="Test answer")
        db.add(query)
        db.commit()
        db.refresh(query)
        return {
            "id": query.id,
            "question": query.question,
            "answer": query.answer,
            "sources": [],
            "created_at": query.created_at,
        }

    monkeypatch.setattr(query_router, "process_question", persist_question)

    for question in ("Question one", "Question two"):
        response = client.post(
            "/query",
            headers=token_one,
            json={"question": question},
        )
        assert response.status_code == 200

    other_history = client.get("/history/", headers=token_two)
    assert other_history.status_code == 200
    assert other_history.json() == []

    first_page = client.get("/history/?skip=0&limit=1", headers=token_one)
    second_page = client.get("/history/?skip=1&limit=1", headers=token_one)

    assert len(first_page.json()) == 1
    assert len(second_page.json()) == 1
    assert first_page.json()[0]["question"] != second_page.json()[0]["question"]


def test_query_and_history_persist(monkeypatch):
    register("persist@example.com")
    headers = bearer_token(login("persist@example.com"))

    monkeypatch.setattr(
        query_router,
        "process_question",
        lambda db, user_id, question: {
            "id": 99,
            "question": question,
            "answer": "Persisted answer",
            "sources": [{"source": "guide.pdf", "page": 1}],
            "created_at": "2026-01-01T00:00:00",
        },
    )

    with TestingSessionLocal() as db:
        user = db.query(User).filter_by(email="persist@example.com").first()
        db.add(
            Query(
                user_id=user.id,
                question="Persisted question",
                answer="Persisted answer",
            )
        )
        db.commit()

    history = client.get("/history/", headers=headers)

    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["question"] == "Persisted question"
