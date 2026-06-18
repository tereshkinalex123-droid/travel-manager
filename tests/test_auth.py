import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register_user_success(client: AsyncClient):
    response = await client.post(
        "/auth/register",
        json={"username": "testuser", "password": "testpassword"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["username"] == "testuser"

@pytest.mark.asyncio
async def test_register_user_duplicate(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={"username": "duplicate_user", "password": "password"},
    )

    response = await client.post(
        "/auth/register",
        json={"username": "duplicate_user", "password": "password"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Username already registered"

@pytest.mark.asyncio
async def test_login_user(client: AsyncClient):
    reg_response = await client.post(
        "/auth/register",
        json={"username": "test_user", "password": "password"},
    )
    assert reg_response.status_code == 200

    response = await client.post(
        "/auth/login",
        data={"username": "test_user", "password": "password"},
    )

    assert response.status_code == 200

    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    assert "access_token_cookie" in response.cookies
    assert "csrf_access_token" in response.cookies


@pytest.mark.asyncio
async def test_login_incorrect_password(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={"username": "wrong_pass_user", "password": "correct_password"}
    )

    response = await client.post(
        "/auth/login",
        data={"username": "wrong_pass_user", "password": "wrong_password"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"