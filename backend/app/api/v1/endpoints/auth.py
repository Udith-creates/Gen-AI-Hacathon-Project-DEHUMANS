"""
Authentication API endpoints
"""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr

from app.core.database import get_async_session
from app.core.config import get_settings
from app.models.user import User, RefreshToken
from app.services.auth_service import AuthService
from app.services.user_service import UserService
from app.core.security import verify_token, get_current_user

router = APIRouter()
security = HTTPBearer()
settings = get_settings()

# Pydantic models for request/response
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    phone: Optional[str] = None
    preferred_language: str = "en"

class GoogleAuth(BaseModel):
    token: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class RefreshTokenRequest(BaseModel):
    refresh_token: str


@router.post("/register", response_model=TokenResponse)
async def register_user(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_async_session)
):
    """Register a new user with email and password"""
    auth_service = AuthService()
    user_service = UserService()
    
    # Check if user already exists
    existing_user = await user_service.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )
    
    # Create new user
    user_dict = {
        "email": user_data.email,
        "password": user_data.password,
        "name": user_data.name,
        "phone": user_data.phone,
        "preferred_language": user_data.preferred_language
    }
    user = await user_service.create_user(db, user_dict)
    
    # Generate tokens
    tokens = await auth_service.create_user_tokens(db, user)
    
    return TokenResponse(**tokens)


@router.post("/login", response_model=TokenResponse)
async def login_user(
    user_credentials: UserLogin,
    db: AsyncSession = Depends(get_async_session)
):
    """Authenticate user with email and password"""
    auth_service = AuthService()
    
    # Authenticate user
    user = await auth_service.authenticate_user(
        db, user_credentials.email, user_credentials.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    # Generate tokens
    tokens = await auth_service.create_user_tokens(db, user)
    
    return TokenResponse(**tokens)


@router.post("/google", response_model=TokenResponse)
async def google_auth(
    google_data: GoogleAuth,
    db: AsyncSession = Depends(get_async_session)
):
    """Authenticate or register user with Google OAuth"""
    auth_service = AuthService(db)
    
    # Verify Google token and get user info
    user_info = await auth_service.verify_google_token(google_data.token)
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google token"
        )
    
    # Find or create user
    user = await auth_service.authenticate_or_create_google_user(user_info)
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    # Generate tokens
    access_token = await auth_service.create_access_token(
        data={"sub": str(user.id), "email": user.email}
    )
    refresh_token = await auth_service.create_refresh_token(user.id)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_async_session)
):
    """Refresh access token using refresh token"""
    auth_service = AuthService(db)
    
    # Validate refresh token and get new access token
    result = await auth_service.refresh_access_token(refresh_data.refresh_token)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )
    
    access_token, new_refresh_token = result
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/logout")
async def logout_user(
    refresh_data: RefreshTokenRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Logout user and revoke refresh token"""
    auth_service = AuthService(db)
    
    # Revoke refresh token
    await auth_service.revoke_refresh_token(refresh_data.refresh_token)
    
    return {"message": "Successfully logged out"}


@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current authenticated user information"""
    return current_user.to_dict()


@router.post("/verify-email/{token}")
async def verify_email(
    token: str,
    db: AsyncSession = Depends(get_async_session)
):
    """Verify user email with verification token"""
    auth_service = AuthService(db)
    
    # Verify email token
    user = await auth_service.verify_email_token(token)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token"
        )
    
    return {"message": "Email verified successfully"}


@router.post("/forgot-password")
async def forgot_password(
    email: EmailStr,
    db: AsyncSession = Depends(get_async_session)
):
    """Send password reset email"""
    auth_service = AuthService(db)
    
    # Send reset email (even if user doesn't exist - security best practice)
    await auth_service.send_password_reset_email(email)
    
    return {"message": "Password reset email sent if account exists"}


@router.post("/reset-password")
async def reset_password(
    token: str,
    new_password: str,
    db: AsyncSession = Depends(get_async_session)
):
    """Reset user password with reset token"""
    auth_service = AuthService(db)
    
    # Reset password
    success = await auth_service.reset_password(token, new_password)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    return {"message": "Password reset successfully"}
