from fastapi.testclient import TestClient

from main import app


def login(client):
    return client.post("/api/login", json={"username": "user", "password": "password"})


def test_login_success_sets_session_cookie():
    client = TestClient(app)
    response = login(client)
    assert response.status_code == 200
    assert response.json() == {"username": "user"}
    assert "httponly" in response.headers["set-cookie"].lower()
    assert client.get("/api/me").json() == {"username": "user"}


def test_login_wrong_credentials_returns_401():
    client = TestClient(app)
    response = client.post("/api/login", json={"username": "user", "password": "wrong"})
    assert response.status_code == 401
    assert client.get("/api/me").status_code == 401


def test_logout_clears_session():
    client = TestClient(app)
    login(client)
    assert client.post("/api/logout").status_code == 200
    assert client.get("/api/me").status_code == 401


def test_protected_routes_require_session():
    client = TestClient(app)
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/hello").status_code == 401


def test_hello_returns_ok_when_logged_in():
    client = TestClient(app)
    login(client)
    response = client.get("/api/hello")
    assert response.status_code == 200
    assert response.json() == {"message": "hello"}


def test_root_returns_kanban_board():
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Kanban Studio" in response.text
    assert response.headers["cache-control"] == "no-cache"


def test_login_page_is_served():
    response = TestClient(app).get("/login/")
    assert response.status_code == 200
    assert "Sign in" in response.text
