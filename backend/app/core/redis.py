"""
Redis configuration and connection management
"""

import json
from typing import Any, Optional, Union
import aioredis
import structlog

from app.core.config import get_settings

logger = structlog.get_logger()

# Redis configuration
settings = get_settings()

# Global Redis connection
redis: Optional[aioredis.Redis] = None


async def init_redis():
    """Initialize Redis connection"""
    global redis
    try:
        redis = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            socket_keepalive=True,
            socket_keepalive_options={},
            health_check_interval=30,
        )
        
        # Test connection
        await redis.ping()
        logger.info("Redis connection established")
        
    except Exception as e:
        logger.error("Failed to initialize Redis", error=str(e))
        raise


async def close_redis():
    """Close Redis connection"""
    global redis
    if redis:
        try:
            await redis.close()
            logger.info("Redis connection closed")
        except Exception as e:
            logger.error("Error closing Redis connection", error=str(e))


class RedisManager:
    """Redis manager for caching and session management"""
    
    def __init__(self):
        self.default_ttl = settings.REDIS_TTL
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from Redis"""
        try:
            value = await redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error("Redis get error", key=key, error=str(e))
            return None
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        ttl: Optional[int] = None
    ) -> bool:
        """Set value in Redis"""
        try:
            ttl = ttl or self.default_ttl
            serialized_value = json.dumps(value, default=str)
            await redis.setex(key, ttl, serialized_value)
            return True
        except Exception as e:
            logger.error("Redis set error", key=key, error=str(e))
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from Redis"""
        try:
            result = await redis.delete(key)
            return result > 0
        except Exception as e:
            logger.error("Redis delete error", key=key, error=str(e))
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in Redis"""
        try:
            return await redis.exists(key) > 0
        except Exception as e:
            logger.error("Redis exists error", key=key, error=str(e))
            return False
    
    async def expire(self, key: str, ttl: int) -> bool:
        """Set TTL for existing key"""
        try:
            return await redis.expire(key, ttl)
        except Exception as e:
            logger.error("Redis expire error", key=key, error=str(e))
            return False
    
    async def incr(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment counter"""
        try:
            return await redis.incr(key, amount)
        except Exception as e:
            logger.error("Redis incr error", key=key, error=str(e))
            return None
    
    async def decr(self, key: str, amount: int = 1) -> Optional[int]:
        """Decrement counter"""
        try:
            return await redis.decr(key, amount)
        except Exception as e:
            logger.error("Redis decr error", key=key, error=str(e))
            return None
    
    # Session management
    async def set_session(
        self, 
        session_id: str, 
        user_id: str, 
        data: dict,
        ttl: Optional[int] = None
    ) -> bool:
        """Store user session"""
        session_data = {
            "user_id": user_id,
            "data": data,
        }
        return await self.set(f"session:{session_id}", session_data, ttl)
    
    async def get_session(self, session_id: str) -> Optional[dict]:
        """Get user session"""
        return await self.get(f"session:{session_id}")
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete user session"""
        return await self.delete(f"session:{session_id}")
    
    # Cache analysis results
    async def cache_analysis_result(
        self, 
        document_id: str, 
        analysis: dict,
        ttl: int = 7200  # 2 hours
    ) -> bool:
        """Cache document analysis result"""
        return await self.set(f"analysis:{document_id}", analysis, ttl)
    
    async def get_cached_analysis(self, document_id: str) -> Optional[dict]:
        """Get cached document analysis"""
        return await self.get(f"analysis:{document_id}")
    
    # Translation cache
    async def cache_translation(
        self, 
        content_hash: str, 
        target_lang: str, 
        translation: str,
        ttl: int = 86400  # 24 hours
    ) -> bool:
        """Cache translation result"""
        key = f"translation:{content_hash}:{target_lang}"
        return await self.set(key, {"translation": translation}, ttl)
    
    async def get_cached_translation(
        self, 
        content_hash: str, 
        target_lang: str
    ) -> Optional[str]:
        """Get cached translation"""
        key = f"translation:{content_hash}:{target_lang}"
        result = await self.get(key)
        return result.get("translation") if result else None
    
    # Rate limiting
    async def is_rate_limited(
        self, 
        identifier: str, 
        limit: int = 100, 
        window: int = 60
    ) -> bool:
        """Check if request is rate limited"""
        key = f"rate_limit:{identifier}"
        try:
            current = await redis.incr(key)
            if current == 1:
                await redis.expire(key, window)
            return current > limit
        except Exception as e:
            logger.error("Rate limit check error", key=key, error=str(e))
            return False
    
    async def get_rate_limit_info(
        self, 
        identifier: str
    ) -> dict:
        """Get rate limit information"""
        key = f"rate_limit:{identifier}"
        try:
            count = await redis.get(key)
            ttl = await redis.ttl(key)
            return {
                "count": int(count) if count else 0,
                "ttl": ttl,
                "reset_time": ttl if ttl > 0 else 0
            }
        except Exception as e:
            logger.error("Rate limit info error", key=key, error=str(e))
            return {"count": 0, "ttl": 0, "reset_time": 0}
    
    # Document processing queue
    async def enqueue_document(self, document_id: str, priority: int = 0) -> bool:
        """Add document to processing queue"""
        try:
            await redis.zadd("document_queue", {document_id: priority})
            return True
        except Exception as e:
            logger.error("Queue enqueue error", document_id=document_id, error=str(e))
            return False
    
    async def dequeue_document(self) -> Optional[str]:
        """Get next document from processing queue"""
        try:
            result = await redis.bzpopmax("document_queue", timeout=1)
            return result[1] if result else None
        except Exception as e:
            logger.error("Queue dequeue error", error=str(e))
            return None
    
    async def get_queue_size(self) -> int:
        """Get processing queue size"""
        try:
            return await redis.zcard("document_queue")
        except Exception as e:
            logger.error("Queue size error", error=str(e))
            return 0
    
    # Health check
    async def health_check(self) -> bool:
        """Check Redis health"""
        try:
            await redis.ping()
            return True
        except Exception as e:
            logger.error("Redis health check failed", error=str(e))
            return False


# Global Redis manager instance
redis_manager = RedisManager()

# Backward compatibility
cache = redis_manager
