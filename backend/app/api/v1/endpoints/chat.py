"""
Chat/Q&A API endpoints for document interaction
"""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from pydantic import BaseModel

from app.core.database import get_async_session
from app.core.security import get_current_user, require_rate_limit, chat_limiter
from app.models.user import User
from app.models.document import Document
from app.models.analysis import DocumentAnalysis
from app.models.session import UserSession
from app.services.ai_service import DocumentAnalysisOrchestrator

router = APIRouter()

# Pydantic models
class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: str
    message_id: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    language: str = "en"

class ChatResponse(BaseModel):
    response: str
    language: str
    timestamp: str
    session_id: str

class SessionResponse(BaseModel):
    id: str
    document_id: Optional[str]
    messages: List[ChatMessage]
    started_at: str
    last_activity: str


@router.post("/sessions", response_model=SessionResponse)
async def create_chat_session(
    document_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Create a new chat session, optionally associated with a document"""
    
    try:
        # If document_id provided, verify ownership
        if document_id:
            doc_result = await db.execute(
                select(Document).where(
                    Document.id == document_id,
                    Document.user_id == current_user.id
                )
            )
            document = doc_result.scalar_one_or_none()
            
            if not document:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Document not found"
                )
        
        # Create session
        session = UserSession(
            user_id=current_user.id,
            document_id=document_id,
            session_data={},
            messages=[]
        )
        
        db.add(session)
        await db.commit()
        await db.refresh(session)
        
        return SessionResponse(
            id=str(session.id),
            document_id=str(session.document_id) if session.document_id else None,
            messages=[],
            started_at=session.started_at.isoformat(),
            last_activity=session.last_activity.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create chat session: {str(e)}"
        )


@router.get("/sessions", response_model=List[SessionResponse])
async def get_chat_sessions(
    document_id: Optional[str] = None,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Get user's chat sessions"""
    
    try:
        query = select(UserSession).where(UserSession.user_id == current_user.id)
        
        if document_id:
            query = query.where(UserSession.document_id == document_id)
        
        query = query.order_by(UserSession.last_activity.desc()).limit(limit)
        
        result = await db.execute(query)
        sessions = result.scalars().all()
        
        return [
            SessionResponse(
                id=str(session.id),
                document_id=str(session.document_id) if session.document_id else None,
                messages=[
                    ChatMessage(
                        role=msg.get("role", "unknown"),
                        content=msg.get("content", ""),
                        timestamp=msg.get("timestamp", ""),
                        message_id=msg.get("message_id")
                    )
                    for msg in session.messages
                ],
                started_at=session.started_at.isoformat(),
                last_activity=session.last_activity.isoformat()
            )
            for session in sessions
        ]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve chat sessions: {str(e)}"
        )


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_chat_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Get a specific chat session"""
    
    try:
        result = await db.execute(
            select(UserSession).where(
                UserSession.id == session_id,
                UserSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found"
            )
        
        return SessionResponse(
            id=str(session.id),
            document_id=str(session.document_id) if session.document_id else None,
            messages=[
                ChatMessage(
                    role=msg.get("role", "unknown"),
                    content=msg.get("content", ""),
                    timestamp=msg.get("timestamp", ""),
                    message_id=msg.get("message_id")
                )
                for msg in session.messages
            ],
            started_at=session.started_at.isoformat(),
            last_activity=session.last_activity.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve chat session: {str(e)}"
        )


@router.post("/sessions/{session_id}/message", response_model=ChatResponse)
async def send_chat_message(
    session_id: str,
    chat_request: ChatRequest,
    current_user: User = Depends(require_rate_limit(chat_limiter)),
    db: AsyncSession = Depends(get_async_session)
):
    """Send a message in a chat session"""
    
    try:
        # Get session
        result = await db.execute(
            select(UserSession).where(
                UserSession.id == session_id,
                UserSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found"
            )
        
        # Add user message to session
        timestamp = datetime.utcnow().isoformat()
        user_message = {
            "role": "user",
            "content": chat_request.message,
            "timestamp": timestamp,
            "message_id": f"user_{len(session.messages)}"
        }
        
        session.messages.append(user_message)
        
        # Generate AI response
        if session.document_id:
            # Document-specific response
            doc_result = await db.execute(
                select(Document).where(Document.id == session.document_id)
            )
            document = doc_result.scalar_one_or_none()
            
            if document and document.status == "analyzed":
                analysis_result = await db.execute(
                    select(DocumentAnalysis).where(DocumentAnalysis.document_id == document.id)
                )
                analysis = analysis_result.scalar_one_or_none()
                
                if analysis:
                    orchestrator = DocumentAnalysisOrchestrator()
                    ai_response = await orchestrator.answer_question(
                        document, analysis, chat_request.message, chat_request.language
                    )
                else:
                    ai_response = "I apologize, but the document analysis is not available yet. Please wait for the analysis to complete."
            else:
                ai_response = "I apologize, but the document is not ready for questions yet. Please wait for processing to complete."
        else:
            # General legal assistance response
            ai_response = f"Thank you for your question: '{chat_request.message}'. As a legal document analysis assistant, I can help you understand legal documents, assess risks, and provide recommendations. Please upload a document to get specific analysis, or ask me general questions about legal concepts."
        
        # Add AI response to session
        response_timestamp = datetime.utcnow().isoformat()
        ai_message = {
            "role": "assistant",
            "content": ai_response,
            "timestamp": response_timestamp,
            "message_id": f"assistant_{len(session.messages)}"
        }
        
        session.messages.append(ai_message)
        session.last_activity = datetime.utcnow()
        
        await db.commit()
        
        return ChatResponse(
            response=ai_response,
            language=chat_request.language,
            timestamp=response_timestamp,
            session_id=session_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send message: {str(e)}"
        )


@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Delete a chat session"""
    
    try:
        result = await db.execute(
            select(UserSession).where(
                UserSession.id == session_id,
                UserSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found"
            )
        
        await db.delete(session)
        await db.commit()
        
        return {"message": "Chat session deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete chat session: {str(e)}"
        )