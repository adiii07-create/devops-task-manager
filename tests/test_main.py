from fastapi.testclient import TestClient
from app.main import app, tasks
import app.main as main

client = TestClient(app)


def setup_function():
    tasks.clear()
    main.task_id_counter = 1


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "Welcome" in response.json()["message"]


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_task():
    response = client.post(
        "/tasks",
        json={
            "title": "Learn Docker",
            "description": "Practice containerization",
            "completed": False,
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Learn Docker"
    assert response.json()["id"] == 1


def test_get_tasks():
    client.post(
        "/tasks",
        json={
            "title": "Learn AWS",
            "description": "Practice EC2",
            "completed": False,
        },
    )

    response = client.get("/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Learn AWS"


def test_update_task():
    client.post(
        "/tasks",
        json={
            "title": "Learn Python",
            "description": "Python basics",
            "completed": False,
        },
    )

    response = client.put(
        "/tasks/1",
        json={
            "title": "Learn Python",
            "description": "Advanced Python",
            "completed": True,
        },
    )

    assert response.status_code == 200
    assert response.json()["completed"] is True
    assert response.json()["description"] == "Advanced Python"


def test_delete_task():
    client.post(
        "/tasks",
        json={
            "title": "Learn Git",
            "description": "Git basics",
            "completed": False,
        },
    )

    response = client.delete("/tasks/1")

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted successfully"

    get_response = client.get("/tasks/1")
    assert get_response.status_code == 404
