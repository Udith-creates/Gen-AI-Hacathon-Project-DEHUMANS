"""
User Service
Handles user CRUD operations and user-related business logic
"""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from fastapi import HTTPException, status
import uuid

from app.models.user import User
from app.services.auth_service import AuthService


class UserService:
    """Service for user-related operations"""
    
    def __init__(self):
        self.auth_service = AuthService()
    
    async def get_user_by_id(self, db: AsyncSession, user_id: str) -> Optional[User]:
        """Get user by ID"""
        try:
            result = await db.execute(select(User).where(User.id == user_id))
            return result.scalar_one_or_none()
        except Exception:
            return None
    
    async def get_user_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            result = await db.execute(select(User).where(User.email == email))
            return result.scalar_one_or_none()
        except Exception:
            return None
    
    async def create_user(self, db: AsyncSession, user_data: dict) -> User:
        """Create a new user"""
        try:
            # Check if user already exists
            existing_user = await self.get_user_by_email(db, user_data["email"])
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User with this email already exists"
                )
            
            # Hash password if provided
            hashed_password = None
            if user_data.get("password"):
                hashed_password = self.auth_service.get_password_hash(user_data["password"])
            
            # Create user
            user = User(
                email=user_data["email"],
                name=user_data["name"],
                phone=user_data.get("phone"),
                preferred_language=user_data.get("preferred_language", "en"),
                hashed_password=hashed_password,
                auth_provider=user_data.get("auth_provider", "email"),
                is_active=True
            )
            
            db.add(user)
            await db.commit()
            await db.refresh(user)
            
            return user
            
        except HTTPException:
            raise
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user"
            )
    
    async def update_user(self, db: AsyncSession, user_id: str, user_data: dict) -> Optional[User]:
        """Update user information"""
        try:
            # Get user
            user = await self.get_user_by_id(db, user_id)
            if not user:
                return None
            
            # Update fields
            for field, value in user_data.items():
                if field == "password" and value:
                    user.hashed_password = self.auth_service.get_password_hash(value)
                elif hasattr(user, field) and field not in ["id", "created_at", "hashed_password"]:
                    setattr(user, field, value)
            
            await db.commit()
            await db.refresh(user)
            
            return user
            
        except Exception:
            await db.rollback()
            return None
    
    async def delete_user(self, db: AsyncSession, user_id: str) -> bool:
        """Soft delete user by deactivating account"""
        try:
            user = await self.get_user_by_id(db, user_id)
            if not user:
                return False
            
            user.is_active = False
            await db.commit()
            
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def verify_user_email(self, db: AsyncSession, email: str) -> bool:
        """Mark user email as verified"""
        try:
            result = await db.execute(
                update(User)
                .where(User.email == email)
                .values(email_verified=True)
            )
            
            await db.commit()
            return result.rowcount > 0
            
        except Exception:
            await db.rollback()
            return False
    
    async def change_user_password(self, db: AsyncSession, user_id: str, old_password: str, new_password: str) -> bool:
        """Change user password with verification"""
        try:
            user = await self.get_user_by_id(db, user_id)
            if not user or not user.hashed_password:
                return False
            
            # Verify old password
            if not self.auth_service.verify_password(old_password, user.hashed_password):
                return False
            
            # Update password
            user.hashed_password = self.auth_service.get_password_hash(new_password)
            await db.commit()
            
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def reset_user_password(self, db: AsyncSession, email: str, new_password: str) -> bool:
        """Reset user password (for password reset flow)"""
        try:
            user = await self.get_user_by_email(db, email)
            if not user:
                return False
            
            user.hashed_password = self.auth_service.get_password_hash(new_password)
            await db.commit()
            
            return True
            
        except Exception:
            await db.rollback()
            return False
    
    async def update_user_subscription(self, db: AsyncSession, user_id: str, subscription_tier: str) -> bool:
        """Update user subscription tier"""
        try:
            valid_tiers = ["free", "premium", "enterprise"]
            if subscription_tier not in valid_tiers:
                return False
            
            result = await db.execute(
                update(User)
                .where(User.id == user_id)
                .values(subscription_tier=subscription_tier)
            )
            
            await db.commit()
            return result.rowcount > 0
            
        except Exception:
            await db.rollback()
            return False
    
    async def get_user_stats(self, db: AsyncSession, user_id: str) -> dict:
        """Get user statistics"""
        try:
            user = await self.get_user_by_id(db, user_id)
            if not user:
                return {}
            
            # Count documents
            from app.models.document import Document
            result = await db.execute(
                select(func.count(Document.id)).where(Document.user_id == user_id)
            )
            document_count = result.scalar() or 0
            
            # Count analyzed documents
            result = await db.execute(
                select(func.count(Document.id)).where(
                    Document.user_id == user_id,
                    Document.status == "analyzed"
                )
            )
            analyzed_count = result.scalar() or 0
            
            return {
                "user_id": str(user.id),
                "email": user.email,
                "name": user.name,
                "subscription_tier": user.subscription_tier,
                "documents_uploaded": document_count,
                "documents_analyzed": analyzed_count,
                "account_created": user.created_at.isoformat() if user.created_at else None,
                "email_verified": user.email_verified
            }
            
        except Exception:
            return {}
    
    async def list_users(self, db: AsyncSession, skip: int = 0, limit: int = 100, active_only: bool = True) -> List[User]:
        """List users with pagination"""
        try:
            query = select(User)
            
            if active_only:
                query = query.where(User.is_active == True)
            
            query = query.offset(skip).limit(limit)
            result = await db.execute(query)
            
            return result.scalars().all()
            
        except Exception:
            return []
    
    async def search_users(self, db: AsyncSession, search_term: str, limit: int = 50) -> List[User]:
        """Search users by name or email"""
        try:
            query = select(User).where(
                (User.name.ilike(f"%{search_term}%")) |
                (User.email.ilike(f"%{search_term}%"))
            ).where(User.is_active == True).limit(limit)
            
            result = await db.execute(query)
            return result.scalars().all()
            
        except Exception:
            return []