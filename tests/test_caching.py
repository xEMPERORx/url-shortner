import pytest
from unittest.mock import AsyncMock, patch
from fastapi import status
from app.models import URL

@pytest.mark.asyncio
async def test_redirect_uses_cache_first(client, db_session, mock_redis):
    mock_get, _ = mock_redis

    short_key = "testKey"
    long_url = "https://example.com"

    mock_get.return_value = long_url

    response = await client.get(f"/s/{short_key}", follow_redirects=False)

    assert response.status_code == status.HTTP_302_FOUND
    assert response.headers["location"] == long_url
    mock_get.assert_called_once_with(short_key)

@pytest.mark.asyncio
async def test_cache_populated_on_miss(client, db_session, mock_redis):
    mock_get, mock_set = mock_redis

    short_key = "dbKey"
    long_url = "https://database.com"

    new_url = URL(id=999999, original_url=long_url, short_key=short_key)
    db_session.add(new_url)
    await db_session.commit()

    mock_get.return_value = None
    response = await client.get(f"/s/{short_key}", follow_redirects=False)

    assert response.status_code == status.HTTP_302_FOUND
    assert response.headers["location"] == long_url
    mock_get.assert_called_once_with(short_key)
    mock_set.assert_called_once_with(short_key, long_url, ex=3600)
