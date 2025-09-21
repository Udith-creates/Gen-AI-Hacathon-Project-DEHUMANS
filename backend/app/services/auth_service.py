"""
Authentication Service
Handles user authentication, JWT tokens, and session management
"""

import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from passlib.context import CryptContext
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status

from app.core.config import get_settings
from app.models.user import User, RefreshToken
from app.core.database import get_async_session

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """Authentication service for user management"""
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_token_expire_days = settings.REFRESH_TOKEN_EXPIRE_DAYS
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    def create_access_token(self, data: Dict[str, Any]) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire, "type": "access"})
        
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_refresh_token(self) -> str:
        """Create a secure refresh token"""
        return secrets.token_urlsafe(32)
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None
    
    async def authenticate_user(self, db: AsyncSession, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        try:
            result = await db.execute(select(User).where(User.email == email))
            user = result.scalar_one_or_none()
            
            if not user or not user.hashed_password:
                return None
            
            if not self.verify_password(password, user.hashed_password):
                return None
            
            if not user.is_active:
                return None
            
            return user
        except Exception:
            return None
    
    async def create_user_tokens(self, db: AsyncSession, user: User, device_info: str = None) -> Dict[str, str]:
        """Create access and refresh tokens for user"""
        # Create access token
        access_token = self.create_access_token(
            data={"sub": str(user.id), "email": user.email}
        )
        
        # Create refresh token
        refresh_token_value = self.create_refresh_token()
        refresh_token_expires = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        
        # Store refresh token in database
        refresh_token = RefreshToken(
            user_id=user.id,
            token=refresh_token_value,
            expires_at=refresh_token_expires,
            device_info=device_info
        )
        
        db.add(refresh_token)
        await db.commit()
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token_value,
            "token_type": "bearer",
            "expires_in": self.access_token_expire_minutes * 60
        }
    
    async def refresh_access_token(self, db: AsyncSession, refresh_token: str) -> Optional[Dict[str, str]]:
        """Refresh access token using refresh token"""
        try:
            # Find refresh token in database
            result = await db.execute(
                select(RefreshToken).where(
                    RefreshToken.token == refresh_token,
                    RefreshToken.revoked == False
                )
            )
            token_record = result.scalar_one_or_none()
            
            if not token_record or not token_record.is_valid():
                return None
            
            # Get user
            result = await db.execute(select(User).where(User.id == token_record.user_id))
            user = result.scalar_one_or_none()
            
            if not user or not user.is_active:
                return None
            
            # Create new access token
            access_token = self.create_access_token(
                data={"sub": str(user.id), "email": user.email}
            )
            
            # Update last activity
            token_record.created_at = datetime.utcnow()
            await db.commit()
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "expires_in": self.access_token_expire_minutes * 60
            }
            
        except Exception:
            return None
    
    async def revoke_refresh_token(self, db: AsyncSession, refresh_token: str) -> bool:
        """Revoke a refresh token"""
        try:
            result = await db.execute(
                select(RefreshToken).where(RefreshToken.token == refresh_token)
            )
            token_record = result.scalar_one_or_none()
            
            if token_record:
                token_record.revoked = True
                await db.commit()
                return True
            
            return False
        except Exception:
            return False
    
    async def revoke_all_user_tokens(self, db: AsyncSession, user_id: str) -> bool:
        """Revoke all refresh tokens for a user"""
        try:
            result = await db.execute(
                select(RefreshToken).where(
                    RefreshToken.user_id == user_id,
                    RefreshToken.revoked == False
                )
            )
            tokens = result.scalars().all()
            
            for token in tokens:
                token.revoked = True
            
            await db.commit()
            return True
        except Exception:
            return False
    
    def generate_email_verification_token(self, email: str) -> str:
        """Generate email verification token"""
        expire = datetime.utcnow() + timedelta(hours=24)
        to_encode = {"email": email, "exp": expire, "type": "email_verification"}
        
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
    
    def verify_email_verification_token(self, token: str) -> Optional[str]:
        """Verify email verification token and return email"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            if payload.get("type") != "email_verification":
                return None
            return payload.get("email")
        except JWTError:
            return None
    
    def generate_password_reset_token(self, email: str) -> str:
        """Generate password reset token"""
        expire = datetime.utcnow() + timedelta(hours=1)
        to_encode = {"email": email, "exp": expire, "type": "password_reset"}
        
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
    
    def verify_password_reset_token(self, token: str) -> Optional[str]:
        """Verify password reset token and return email"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            if payload.get("type") != "password_reset":
                return None
            return payload.get("email")
        except JWTError:
            return None


class GoogleAuthService:
    """Google OAuth authentication service"""
    
    def __init__(self):
        self.client_id = settings.GOOGLE_OAUTH_CLIENT_ID
        self.client_secret = settings.GOOGLE_OAUTH_CLIENT_SECRET
    
    async def verify_google_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify Google OAuth token and return user info
        
        Args:
            token: Google OAuth token
            
        Returns:
            User info dictionary or None if invalid
        """
        try:
            # In production, verify token with Google
            # For development, simulate verification
            
            # This would typically use google.auth.transport.requests
            # and google.oauth2.id_token to verify the token
            
            # Simulated user info
            user_info = {
                "sub": "1234567890",
                "email": "user@gmail.com",
                "name": "Test User",
                "picture": "https://example.com/picture.jpg",
                "email_verified": True
            }
            
            return user_info
            
        except Exception:
            return None
    
    async def get_or_create_google_user(self, db: AsyncSession, user_info: Dict[str, Any]) -> User:
        """Get existing Google user or create new one"""
        try:
            # Check if user exists by Google ID
            result = await db.execute(
                select(User).where(User.google_id == user_info["sub"])
            )
            user = result.scalar_one_or_none()
            
            if user:
                return user
            
            # Check if user exists by email
            result = await db.execute(
                select(User).where(User.email == user_info["email"])
            )
            user = result.scalar_one_or_none()
            
            if user:
                # Link Google account to existing user
                user.google_id = user_info["sub"]
                user.auth_provider = "google"
                user.email_verified = user_info.get("email_verified", False)
                if user_info.get("picture"):
                    user.profile_picture = user_info["picture"]
                await db.commit()
                return user
            
            # Create new user
            user = User(
                email=user_info["email"],
                name=user_info["name"],
                google_id=user_info["sub"],
                auth_provider="google",
                email_verified=user_info.get("email_verified", False),
                profile_picture=user_info.get("picture"),
                is_active=True
            )
            
            db.add(user)
            await db.commit()
            await db.refresh(user)
            
            return user
            
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create or retrieve Google user"
            )