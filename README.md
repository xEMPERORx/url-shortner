# URL Shortener

A URL shortener API built with FastAPI, async SQLAlchemy, and Redis caching.

## Features

- **Shorten URLs** — submit a long URL and get back a short, unique key
- **Redirect** — visiting a short URL redirects to the original URL
- **Click tracking** — every redirect increments a click counter
- **Stats endpoint** — look up the original URL and click count for a short key
- **Redis-backed caching** — redirects are served from Redis when possible, falling back to the database on a cache miss (and repopulating the cache)
- **Collision-free key generation** — short keys are derived from Snowflake IDs encoded in Base62, so no ID collisions or lookup-before-insert checks are needed

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) (async) + [aiosqlite](https://github.com/omnilib/aiosqlite) — database layer (SQLite)
- [Redis](https://redis.io/) — caching layer for hot redirects
- [snowflake-id](https://pypi.org/project/snowflake-id/) — distributed unique ID generation
- [uv](https://docs.astral.sh/uv/) — dependency and environment management
- [pytest](https://docs.pytest.org/) + `pytest-asyncio` — testing

## Getting Started

### Prerequisites

- Python >= 3.11
- [uv](https://docs.astral.sh/uv/)
- A running Redis instance (defaults to `redis://localhost:6379/0`)

### Installation

```bash
uv sync
```

### Configuration

The Redis connection URL can be overridden with an environment variable:

```bash
export REDIS_URL="redis://localhost:6379/0"
```

The app uses a local SQLite database (`shortener.db`) by default; tables are created automatically on startup.

### Running the app

```bash
uv run fastapi dev app/main.py
```

The API will be available at `http://localhost:8000`.

### Running tests

```bash
uv run pytest
```

## API Endpoints

| Method | Path                      | Description                                     |
|--------|---------------------------|--------------------------------------------------|
| POST   | `/urls/`                  | Create a short URL from a given `original_url`   |
| GET    | `/s/{short_key}`          | Redirect to the original URL (302)                |
| GET    | `/urls/{short_key}/stats` | Get the original URL and click count               |

### Example

```bash
curl -X POST http://localhost:8000/urls/ \
  -H "Content-Type: application/json" \
  -d '{"original_url": "https://google.com/"}'
```

```json
{
  "short_key": "1B3z",
  "short_url": "http://localhost:8000/s/1B3z",
  "original_url": "https://google.com/"
}
```

## How it works

1. On creation, a unique Snowflake ID is generated and encoded to a short, Base62 string (`short_key`), which is stored alongside the original URL in SQLite.
2. On redirect, the app first checks Redis for the short key. On a cache hit, it redirects immediately and refreshes the cache TTL (1 hour). On a cache miss, it looks up the URL in the database, caches it in Redis (1 hour TTL), then redirects.
3. Each redirect increments the `click_count` for that short key in the database.

## Project Structure

```
app/
├── main.py           # FastAPI routes
├── models.py         # SQLAlchemy models and DB access functions
├── schemas.py        # Pydantic request/response schemas
├── database.py       # Async SQLAlchemy engine/session setup
├── redis_client.py   # Redis client and dependency
└── utils.py          # Snowflake ID generation + Base62 encode/decode
tests/
├── test_url.py        # URL creation, redirect, and stats tests
└── test_caching.py    # Redis cache hit/miss behavior tests
```
