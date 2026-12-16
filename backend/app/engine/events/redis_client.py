import redis.asyncio as redis
from app.core.config import REDIS_URL

redis_client = redis.from_url(
    REDIS_URL,
    decode_responses=True,
)
async def test_connection():
    try:
        print("REDIS URL:", REDIS_URL)
        print("PING:", await redis_client.ping())
    except Exception as e:
        print("REDIS ERROR:", e)