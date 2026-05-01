from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import Base, get_db
from app.models import URL, create_url_in_db, get_url_by_key, increment_click
from app.redis_client import get_redis
from app.schemas import URLCreate, URLStats
from app.utils import encode_base62, get_next_id
from app.database import engine
from app.models import URL

@asynccontextmanager
async def lifespan(app: FastAPI):

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(lifespan=lifespan)


@app.post("/urls/", status_code=status.HTTP_201_CREATED)
async def create_short_url(
    url_in: URLCreate,
    db: AsyncSession = Depends(get_db),
):
    unique_id = get_next_id()

    short_key = encode_base62(unique_id)

    url = URL(
        id = unique_id,
        original_url=str(url_in.original_url),
        short_key=short_key,
        click_count=0,
    )
    created_url = await create_url_in_db(db, url)

    short_url = f"http://localhost:8000/s/{created_url.short_key}"

    return {
        "short_key": created_url.short_key,
        "short_url": short_url,
        "original_url": created_url.original_url,
    }

@app.get("/s/{short_key}")
async def redirect_url(
    short_key: str,
    db: AsyncSession = Depends(get_db),
    redis = Depends(get_redis),
):

    cached_url = await redis.get(short_key)
    if cached_url:
        await redis.expire(short_key,3600)
        await increment_click(db, short_key)
        return RedirectResponse(url=cached_url, status_code=302)

    url = await get_url_by_key(db, short_key)
    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    await redis.set(short_key, url.original_url, ex=3600)

    await increment_click(db, short_key)

    return RedirectResponse(
        url=url.original_url,
        status_code=status.HTTP_302_FOUND,
    )


@app.get("/urls/{short_key}/stats", response_model=URLStats)
async def url_stats(
    short_key: str,
    db: AsyncSession = Depends(get_db),
):
    url = await get_url_by_key(db, short_key)
    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return URLStats(
        short_key=url.short_key,
        original_url=url.original_url,
        click_count=url.click_count,
    )
