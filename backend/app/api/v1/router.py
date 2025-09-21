"""
API v1 router configuration
"""

from fastapi import APIRouter
from app.api.v1.endpoints import auth, documents, analysis, users, chat, translate

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(translate.router, prefix="/translate", tags=["translation"])
