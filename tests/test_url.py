import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


BASE_URL = "http://localhost:8000"

@pytest.mark.asyncio
async def test_create_short_url_returns_201(client: AsyncClient):

    resp = await client.post("/urls/", json={"original_url": "https://google.com/"})

    assert resp.status_code == 201
    data = resp.json()
    assert "short_key" in data
    assert "short_url" in data
    assert data["short_url"].startswith(f"{BASE_URL}/s/")
    assert data["short_url"].endswith(data["short_key"])


@pytest.mark.asyncio
async def test_redirect_works_with_short_key(client: AsyncClient, db_session: AsyncSession):

    create_resp = await client.post(
        "/urls/",
        json={"original_url": "https://google.com/"}
    )
    assert create_resp.status_code == 201
    short_key = create_resp.json()["short_key"]

    redirect_resp = await client.get(
        f"/s/{short_key}",
        follow_redirects=False,
    )
    assert redirect_resp.status_code == 302
    assert redirect_resp.headers["location"] == "https://google.com/"


@pytest.mark.asyncio
async def test_redirect_counts_clicks(client: AsyncClient, db_session: AsyncSession):

    create_resp = await client.post(
        "/urls/",
        json={"original_url": "https://google.com/"}
    )
    assert create_resp.status_code == 201
    short_key = create_resp.json()["short_key"]

    await client.get(f"/s/{short_key}", follow_redirects=False)

    stats_resp = await client.get(f"/urls/{short_key}/stats")
    assert stats_resp.status_code == 200
    data = stats_resp.json()
    assert data["short_key"] == short_key
    assert data["click_count"] == 1
