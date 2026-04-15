import sys
from pathlib import Path

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app  # noqa: E402


def test_healthcheck():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_task_crud_flow():
    with TestClient(app) as client:
        create_response = client.post(
            "/api/tasks",
            json={
                "title": "Проверка БД",
                "description": "Создать запись и убедиться, что она сохранилась в SQLite.",
                "priority": "high",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        list_response = client.get("/api/tasks")
        assert list_response.status_code == 200
        assert any(task["id"] == task_id for task in list_response.json())

        update_response = client.put(
            f"/api/tasks/{task_id}",
            json={"completed": True, "priority": "medium"},
        )
        assert update_response.status_code == 200
        assert update_response.json()["completed"] is True
        assert update_response.json()["priority"] == "medium"

        delete_response = client.delete(f"/api/tasks/{task_id}")
        assert delete_response.status_code == 204

        not_found_response = client.get(f"/api/tasks/{task_id}")
        assert not_found_response.status_code == 404
