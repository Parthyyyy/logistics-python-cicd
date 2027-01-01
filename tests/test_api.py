import pytest
from fastapi.testclient import TestClient

from app.main import app, shipments

PARCEL = {"shipment_id": "SHP001", "origin": "Mumbai", "destination": "Delhi", "status": "In Transit"}


@pytest.fixture
def client():
    shipments.clear()
    return TestClient(app)


def test_health(client):
    answer = client.get("/health")
    assert answer.status_code == 200
    assert answer.json() == {"status": "healthy"}


def test_create_then_read(client):
    assert client.post("/shipments/", json=PARCEL).status_code == 201
    assert client.get("/shipments/SHP001").json() == PARCEL
    assert client.get("/shipments/").json() == [PARCEL]


def test_status_defaults_to_pending(client):
    parcel = {k: v for k, v in PARCEL.items() if k != "status"}
    assert client.post("/shipments/", json=parcel).json()["status"] == "Pending"


def test_same_id_twice_is_refused(client):
    client.post("/shipments/", json=PARCEL)
    assert client.post("/shipments/", json=PARCEL).status_code == 409


def test_change_status(client):
    client.post("/shipments/", json=PARCEL)
    assert client.patch("/shipments/SHP001", json={"status": "Delivered"}).json()["status"] == "Delivered"
    assert client.get("/shipments/SHP001").json()["status"] == "Delivered"


def test_unknown_shipment(client):
    assert client.get("/shipments/NOPE").status_code == 404
    assert client.patch("/shipments/NOPE", json={"status": "Delivered"}).status_code == 404


@pytest.mark.parametrize("change", [{"shipment_id": ""}, {"shipment_id": "a/b"}, {"origin": ""}, {"status": "Lost"}])
def test_bad_input_is_refused(client, change):
    assert client.post("/shipments/", json=PARCEL | change).status_code == 422
