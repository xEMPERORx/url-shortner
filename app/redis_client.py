from redis import asyncio as aioredis
import os

# Use an environment variable for the Redis URL (e.g., redis://localhost:6379/0)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Create a global Redis client
redis_client = aioredis.from_url(REDIS_URL, decode_responses=True)

async def get_redis():
    """Dependency to inject the Redis client into FastAPI routes."""
    return redis_client
