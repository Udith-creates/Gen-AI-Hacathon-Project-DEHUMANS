"""
User management API endpoints
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr

from app.core.database import get_async_session
from app.core.security import get_current_user, get_premium_user
from app.models.user import User
from app.services.user_service import UserService

router = APIRouter()

# Pydantic models
class UserProfile(BaseModel):
    name: str
    phone: Optional[str] = None
    preferred_language: str = "en"

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    phone: Optional[str]
    preferred_language: str
    subscription_tier: str
    email_verified: bool
    created_at: str

class UserStatsResponse(BaseModel):
    user_id: str
    email: str
    name: str
    subscription_tier: str
    documents_uploaded: int
    documents_analyzed: int
    account_created: str
    email_verified: bool

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """Get current user profile"""
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        phone=current_user.phone,
        preferred_language=current_user.preferred_language,
        subscription_tier=current_user.subscription_tier,
        email_verified=current_user.email_verified,
        created_at=current_user.created_at.isoformat()
    )


@router.put("/me", response_model=UserResponse)
async def update_user_profile(
    profile_data: UserProfile,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Update current user profile"""
    user_service = UserService()
    
    update_data = {
        "name": profile_data.name,
        "phone": profile_data.phone,
        "preferred_language": profile_data.preferred_language
    }
    
    updated_user = await user_service.update_user(db, str(current_user.id), update_data)
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )
    
    return UserResponse(
        id=str(updated_user.id),
        email=updated_user.email,
        name=updated_user.name,
        phone=updated_user.phone,
        preferred_language=updated_user.preferred_language,
        subscription_tier=updated_user.subscription_tier,
        email_verified=updated_user.email_verified,
        created_at=updated_user.created_at.isoformat()
    )


@router.post("/change-password")
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Change user password"""
    user_service = UserService()
    
    success = await user_service.change_user_password(
        db, str(current_user.id), password_data.old_password, password_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid current password"
        )
    
    return {"message": "Password changed successfully"}


@router.get("/stats", response_model=UserStatsResponse)
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Get user statistics"""
    user_service = UserService()
    
    stats = await user_service.get_user_stats(db, str(current_user.id))
    
    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User stats not found"
        )
    
    return UserStatsResponse(**stats)


@router.delete("/me")
async def delete_user_account(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Delete current user account (soft delete)"""
    user_service = UserService()
    
    success = await user_service.delete_user(db, str(current_user.id))
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete account"
        )
    
    return {"message": "Account deleted successfully"}