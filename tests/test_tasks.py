import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock
import uuid

@pytest.fixture(autouse=True)
def mock_background_tasks():
    with patch("fastapi.BackgroundTasks.add_task") as mock:
        yield mock

@pytest.fixture(autouse=True)
def mock_fetch_weather():
    with patch("services.weather.fetch_weather", new_callable=AsyncMock) as mock:
        mock.return_value = {"temp_c": 22.5, "condition": "Sunny"}
        yield mock

@pytest.fixture
async def auth_client(client: AsyncClient) -> AsyncClient:

    unique_username = f"user_{uuid.uuid4().hex[:8]}"

    reg_resp = await client.post(
        "/auth/register",
        json={"username": unique_username, "password": "testpassword"}
    )
    assert reg_resp.status_code == 200

    login_resp = await client.post(
        "/auth/login",
        data={"username": unique_username, "password": "testpassword"}
    )
    assert login_resp.status_code == 200

    csrf_token = login_resp.cookies.get("csrf_access_token")
    assert csrf_token is not None

    client.headers.update({"X-CSRF-Token": csrf_token})
    return client

@pytest.mark.asyncio
async def test_create_success(auth_client: AsyncClient):
    response = await auth_client.post(
        "/tasks/",
        json={"title": "Test Trip", "city": "Berlin", "description": "Trip details", "is_completed": False}
    )

    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["title"] == "Test Trip"
    assert data["city"] == "Berlin"
    assert data["weather_cache"] is None


@pytest.mark.asyncio
async def test_get_tasks_list(auth_client: AsyncClient):
    await auth_client.post(
        "/tasks/",
        json={"title": "Task 1", "city": "Paris", "is_completed": False}
    )

    response = await auth_client.get("/tasks/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Task 1"


@pytest.mark.asyncio
async def test_get_single_task(auth_client: AsyncClient):
    create_resp = await auth_client.post(
        "/tasks/",
        json={"title": "Task 1", "city": "Paris", "is_completed": False}
    )
    task_id = create_resp.json()["id"]

    response = await auth_client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Task 1"


@pytest.mark.asyncio
async def test_update_task(auth_client: AsyncClient):
    create_resp = await auth_client.post(
        "/tasks/",
        json={"title": "Task 1", "city": "Paris", "is_completed": False}
    )
    task_id = create_resp.json()["id"]

    response = await auth_client.put(
        f"/tasks/{task_id}",
        json={"title": "Updated Task", "is_completed": True}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Task"
    assert data["is_completed"] is True

@pytest.mark.asyncio
async def test_delete_task(auth_client: AsyncClient):
    create_resp = await auth_client.post(
        "/tasks/",
        json={"title": "Task 1", "city": "Paris", "is_completed": False}
    )
    task_id = create_resp.json()["id"]

    response = await auth_client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    get_resp = await auth_client.get(f"/tasks/{task_id}")
    assert get_resp.status_code == 404