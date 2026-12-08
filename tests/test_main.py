import pytest
from fastapi.testclient import TestClient
import app.main as main

@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_PATH", str(tmp_path / "test.db"))
    main.initialize_database()
    with TestClient(main.app) as test_client:
        yield test_client

def payload(**overrides):
    data = {"title": "Learn Kubernetes", "description": "Deploy the API", "completed": False}
    data.update(overrides)
    return data

def test_home_and_health(client):
    assert client.get("/").status_code == 200
    assert client.get("/health").json()["database"] == "connected"
    assert client.get("/ready").status_code == 200

def test_create_and_list_tasks(client):
    response = client.post("/tasks", json=payload())
    assert response.status_code == 201
    assert response.json()["title"] == "Learn Kubernetes"
    assert len(client.get("/tasks").json()) == 1

def test_get_update_delete_task(client):
    created = client.post("/tasks", json=payload()).json()
    task_id = created["id"]
    updated = client.put(f"/tasks/{task_id}", json=payload(completed=True))
    assert updated.status_code == 200
    assert updated.json()["completed"] is True
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404

def test_missing_task_returns_404(client):
    assert client.get("/tasks/999").status_code == 404
    assert client.put("/tasks/999", json=payload()).status_code == 404
    assert client.delete("/tasks/999").status_code == 404

def test_validation_rejects_empty_title(client):
    assert client.post("/tasks", json=payload(title="")).status_code == 422

def test_metrics_exposed(client):
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
