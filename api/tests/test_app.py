import os
os.environ["DATABASE_URL"] = "postgresql://invalid:invalid@127.0.0.1:1/invalid"
from app import app

def test_liveness():
    response = app.test_client().get("/health/live")
    assert response.status_code == 200
    assert response.json["status"] == "alive"

def test_index():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert response.json["service"] == "sample-api"
