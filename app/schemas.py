from pydantic import BaseModel, HttpUrl
from typing import Optional


class URLCreate(BaseModel):
    original_url: HttpUrl


class URLStats(BaseModel):
    short_key: str
    original_url: HttpUrl
    click_count: int
