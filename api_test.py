from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

def test_create_courier_missing_param():
    response = client.post("/couriers", data={
        "courier_id": 1,
        "regions": [1],
        "working_hours": ["09:00-18:00"]
    })
    assert response.status_code == 422

def test_create_courier_single_region():
    response = client.post("/couriers", data={
        "courier_id": 7,
        "courier_type": "bike",
        "regions": [1],
        "working_hours": ["09:00-18:00"],
        "earnings": 100
    })
    assert response.status_code == (200, 303)

def test_create_courier_wrong_type():
    response = client.post("/couriers", data={
        "courier_id": "abc",
        "courier_type": "foot",
        "regions": "1,2",
        "working_hours": "09:00-18:00"
    })
    assert response.status_code == 422

def test_create_order_palindrome_region():
    response = client.post("/orders/", data={
        "weight": 2,
        "region": 1,
        "delivery_hours": ["10:00-12:00"]
    })
    assert response.status_code in (200, 303)

def test_create_order_missing_weight():
    response = client.post("/orders", data={
        "region": 1,
        "delivery_hours": "10:00-12:00"
    })
    assert response.status_code == 422

def test_create_order_wrong_weight_type():
    response = client.post("/orders", data={
        "weight": "heavy",
        "region": 1,
        "delivery_hours": "10:00-12:00"
    })
    assert response.status_code == 422

def test_create_order_single_delivery_hour():
    response = client.post("/orders", data={
        "weight": 1,
        "region": 2,
        "delivery_hours": "09:00"
    })
    assert response.status_code == 422