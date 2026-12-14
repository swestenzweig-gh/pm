from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_hello_returns_ok():
    response = client.get("/api/hello")
    assert response.status_code == 200
    assert response.json() == {"message": "hello"}


def test_root_returns_kanban_board():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Kanban Studio" in response.text
