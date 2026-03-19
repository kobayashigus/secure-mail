from redis import Redis
import os

def get_redis():
    client = Redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"), decode_responses=True)
    try:
        yield client
    finally:
        client.close()