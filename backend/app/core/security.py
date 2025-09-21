"""
Security utilities for authentication and authorization
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_async_session
from app.core.config import get_settings
from app.models.user import User
from app.services.auth_service import AuthService

settings = get_settings()
security = HTTPBearer()
auth_service = AuthService()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_async_session)
) -> User:
    """
    Get current authenticated user from JWT token
    
    Args:
        credentials: HTTP Bearer credentials
        db: Database session
        
    Returns:
        User model instance
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Verify token
        payload = auth_service.verify_token(credentials.credentials)
        if payload is None:
            raise credentials_exception
        
        # Check token type
        if payload.get("type") != "access":
            raise credentials_exception
        
        # Get user ID from token
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        
        # Get user from database
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if user is None or not user.is_active:
            raise credentials_exception
        
        return user
        
    except HTTPException:
        raise
    except Exception:
        raise credentials_exception


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current active user (additional check for active status)
    
    Args:
        current_user: Current user from get_current_user
        
    Returns:
        User model instance
        
    Raises:
        HTTPException: If user is inactive
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


async def get_current_verified_user(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Get current verified user (additional check for email verification)
    
    Args:
        current_user: Current user from get_current_active_user
        
    Returns:
        User model instance
        
    Raises:
        HTTPException: If user email is not verified
    """
    if not current_user.email_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email not verified"
        )
    return current_user


async def get_premium_user(
    current_user: User = Depends(get_current_verified_user)
) -> User:
    """
    Get current premium user (requires premium or enterprise subscription)
    
    Args:
        current_user: Current user from get_current_verified_user
        
    Returns:
        User model instance
        
    Raises:
        HTTPException: If user doesn't have premium access
    """
    if current_user.subscription_tier not in ["premium", "enterprise"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Premium subscription required"
        )
    return current_user


async def get_enterprise_user(
    current_user: User = Depends(get_current_verified_user)
) -> User:
    """
    Get current enterprise user (requires enterprise subscription)
    
    Args:
        current_user: Current user from get_current_verified_user
        
    Returns:
        User model instance
        
    Raises:
        HTTPException: If user doesn't have enterprise access
    """
    if current_user.subscription_tier != "enterprise":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Enterprise subscription required"
        )
    return current_user


def verify_token(token: str) -> Optional[dict]:
    """
    Verify JWT token and return payload
    
    Args:
        token: JWT token string
        
    Returns:
        Token payload or None if invalid
    """
    return auth_service.verify_token(token)


def require_subscription_tier(required_tier: str):
    """
    Dependency factory for requiring specific subscription tiers
    
    Args:
        required_tier: Required subscription tier (free, premium, enterprise)
        
    Returns:
        FastAPI dependency function
    """
    async def subscription_dependency(
        current_user: User = Depends(get_current_verified_user)
    ) -> User:
        tier_hierarchy = {
            "free": 0,
            "premium": 1,
            "enterprise": 2
        }
        
        user_tier_level = tier_hierarchy.get(current_user.subscription_tier, 0)
        required_tier_level = tier_hierarchy.get(required_tier, 0)
        
        if user_tier_level < required_tier_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"{required_tier.title()} subscription required"
            )
        
        return current_user
    
    return subscription_dependency


def check_document_ownership(user: User, document_user_id: str) -> bool:
    """
    Check if user owns the document
    
    Args:
        user: Current user
        document_user_id: Document owner user ID
        
    Returns:
        True if user owns the document
    """
    return str(user.id) == str(document_user_id)


def require_document_access(user: User, document_user_id: str):
    """
    Require user to have access to document
    
    Args:
        user: Current user
        document_user_id: Document owner user ID
        
    Raises:
        HTTPException: If user doesn't have access
    """
    if not check_document_ownership(user, document_user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this document"
        )


class RateLimiter:
    """Simple rate limiter for API endpoints"""
    
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.requests = {}
    
    def is_allowed(self, user_id: str) -> bool:
        """Check if user is within rate limits"""
        from datetime import datetime, timedelta
        
        now = datetime.utcnow()
        minute_ago = now - timedelta(minutes=1)
        
        # Clean old requests
        if user_id in self.requests:
            self.requests[user_id] = [
                req_time for req_time in self.requests[user_id]
                if req_time > minute_ago
            ]
        else:
            self.requests[user_id] = []
        
        # Check limit
        if len(self.requests[user_id]) >= self.requests_per_minute:
            return False
        
        # Record request
        self.requests[user_id].append(now)
        return True


# Global rate limiter instances
document_upload_limiter = RateLimiter(requests_per_minute=10)
ai_analysis_limiter = RateLimiter(requests_per_minute=5)
chat_limiter = RateLimiter(requests_per_minute=30)


def require_rate_limit(limiter: RateLimiter):
    """
    Dependency factory for rate limiting
    
    Args:
        limiter: RateLimiter instance
        
    Returns:
        FastAPI dependency function
    """
    async def rate_limit_dependency(
        current_user: User = Depends(get_current_user)
    ) -> User:
        if not limiter.is_allowed(str(current_user.id)):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again later."
            )
        return current_user
    
    return rate_limit_dependency