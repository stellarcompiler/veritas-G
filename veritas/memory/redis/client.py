import redis
from veritas.config import Config, logger

class RedisClient:
    _instance = None

    @classmethod
    def get_client(cls):
        """Returns a singleton Redis client instance."""
        if cls._instance is None:
            try:
                cls._instance = redis.Redis(
                    host=Config.REDIS_HOST,
                    port=Config.REDIS_PORT,
                    db=Config.REDIS_DB,
                    decode_responses=Config.REDIS_DECODE_RESPONSES
                )
                # Test connection
                cls._instance.ping()
                logger.info(f"Connected to Redis at {Config.REDIS_HOST}:{Config.REDIS_PORT}")
            except redis.ConnectionError as e:
                logger.error(f"Failed to connect to Redis: {e}")
                raise e
        return cls._instance

# Expose a ready-to-use function or object if needed, 
# but lazy loading via get_client() is safer for production apps.
def get_redis_connection():
    return RedisClient.get_client()