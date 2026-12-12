from app.config import settings
import redis

redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)