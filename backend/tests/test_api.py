
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def create_receipt(client):
    response = client.post(
        "/api/receipts",
        json={"title": "Ужин в кафе"},
    )
    assert response.status_code == 201
    return response.json()


def test_health_check(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_receipt(client):
    response = client.post(
        "/api/receipts",
        json={"title": "Ужин"},
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Ужин"


def test_create_receipt_without_title(client):
    response = client.post(
        "/api/receipts",
        json={"title": ""},
    )

    assert response.status_code == 422


def test_add_participant(client):
    receipt = create_receipt(client)

    response = client.post(
        f"/api/receipts/{receipt['id']}/participants",
        json={"name": "Иван"},
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Иван"


def test_duplicate_participant(client):
    receipt = create_receipt(client)
    url = f"/api/receipts/{receipt['id']}/participants"

    client.post(url, json={"name": "Иван"})
    response = client.post(url, json={"name": "Иван"})

    assert response.status_code == 409


def test_add_expense(client):
    receipt = create_receipt(client)

    participant = client.post(
        f"/api/receipts/{receipt['id']}/participants",
        json={"name": "Иван"},
    ).json()

    response = client.post(
        f"/api/receipts/{receipt['id']}/expenses",
        json={
            "name": "Пицца",
            "amount_kopecks": 90000,
            "paid_by_participant_id": participant["id"],
        },
    )

    assert response.status_code == 201
    assert response.json()["amount_kopecks"] == 90000


def test_add_expense_with_invalid_payer(client):
    receipt = create_receipt(client)

    response = client.post(
        f"/api/receipts/{receipt['id']}/expenses",
        json={
            "name": "Пицца",
            "amount_kopecks": 90000,
            "paid_by_participant_id": 999,
        },
    )

    assert response.status_code == 400


def test_calculate_receipt(client):
    receipt = create_receipt(client)
    receipt_id = receipt["id"]

    participants = []

    for name in ["Иван", "Пётр", "Анна"]:
        response = client.post(
            f"/api/receipts/{receipt_id}/participants",
            json={"name": name},
        )
        participants.append(response.json())

    expenses = [
        ("Пицца", 90000, participants[0]["id"], [participants[0]["id"], participants[1]["id"]]),
        ("Бургер", 50000, participants[1]["id"], [participants[1]["id"]]),
        ("Паста", 60000, participants[2]["id"], [participants[2]["id"]]),
    ]

    for name, amount, payer_id, share_ids in expenses:
        expense = client.post(
            f"/api/receipts/{receipt_id}/expenses",
            json={
                "name": name,
                "amount_kopecks": amount,
                "paid_by_participant_id": payer_id,
            },
        ).json()

        distribution = client.put(
            f"/api/receipts/{receipt_id}/expenses/{expense['id']}/shares",
            json={
                "mode": "equal",
                "participant_ids": share_ids,
            },
        )

        assert distribution.status_code == 200

    response = client.get(
        f"/api/receipts/{receipt_id}/calculate"
    )

    assert response.status_code == 200

    result = response.json()

    balances = {
        item["name"]: item["balance_kopecks"]
        for item in result["balances"]
    }

    assert result["total_kopecks"] == 200000
    assert balances["Иван"] == 45000
    assert balances["Пётр"] == -45000
    assert balances["Анна"] == 0

    assert len(result["transfers"]) == 1
    assert result["transfers"][0]["amount_kopecks"] == 45000


def test_delete_receipt(client):
    receipt = create_receipt(client)

    response = client.delete(
        f"/api/receipts/{receipt['id']}"
    )

    assert response.status_code == 204

    response = client.get(
        f"/api/receipts/{receipt['id']}"
    )

    assert response.status_code == 404
