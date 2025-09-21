"""
Document management API endpoints
"""

import os
import uuid
import aiofiles
from typing import List, Optional
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, HTTPException, Depends, status, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from pydantic import BaseModel

from app.core.database import get_async_session
from app.core.config import get_settings
from app.core.security import get_current_user, require_rate_limit, document_upload_limiter, ai_analysis_limiter
from app.models.user import User
from app.models.document import Document
from app.models.analysis import DocumentAnalysis
from app.services.ai_service import DocumentAnalysisOrchestrator

router = APIRouter()
settings = get_settings()

# Pydantic models
class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    file_size: int
    status: str
    message: str

class DocumentListResponse(BaseModel):
    id: str
    original_filename: str
    file_size: int
    status: str
    language: str
    document_type: Optional[str]
    created_at: str
    processing_completed_at: Optional[str]
    has_analysis: bool

class DocumentDetailResponse(BaseModel):
    id: str
    original_filename: str
    file_size: int
    mime_type: str
    language: str
    document_type: Optional[str]
    status: str
    error_message: Optional[str]
    page_count: Optional[int]
    word_count: Optional[int]
    created_at: str
    processing_started_at: Optional[str]
    processing_completed_at: Optional[str]
    analysis: Optional[dict]

class DocumentQuestionRequest(BaseModel):
    question: str
    language: str = "en"

class DocumentQuestionResponse(BaseModel):
    question: str
    answer: str
    language: str
    timestamp: str


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    language: str = "auto",
    current_user: User = Depends(require_rate_limit(document_upload_limiter)),
    db: AsyncSession = Depends(get_async_session)
):
    """Upload a document for analysis"""
    
    # Validate file
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided"
        )
    
    # Check file size
    if file.size and file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE} bytes"
        )
    
    # Check file type
    allowed_types = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "image/jpeg",
        "image/png"
    ]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File type not supported. Please upload PDF, DOCX, JPG, or PNG files."
        )
    
    try:
        # Create upload directory if it doesn't exist
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix
        unique_filename = f"{file_id}{file_extension}"
        file_path = upload_dir / unique_filename
        
        # Save file
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Create document record
        document = Document(
            user_id=current_user.id,
            original_filename=file.filename,
            file_path=str(file_path),
            file_size=len(content),
            mime_type=file.content_type,
            language=language,
            status="uploaded"
        )
        
        db.add(document)
        await db.commit()
        await db.refresh(document)
        
        # Schedule background processing
        background_tasks.add_task(process_document_async, str(document.id))
        
        return DocumentUploadResponse(
            id=str(document.id),
            filename=document.original_filename,
            file_size=document.file_size,
            status=document.status,
            message="Document uploaded successfully and processing has started"
        )
        
    except Exception as e:
        await db.rollback()
        # Clean up file if it was created
        if 'file_path' in locals() and file_path.exists():
            file_path.unlink()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload document: {str(e)}"
        )


@router.get("/", response_model=List[DocumentListResponse])
async def list_documents(
    skip: int = 0,
    limit: int = 20,
    status_filter: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """List user's documents with optional filtering"""
    
    try:
        query = select(Document).where(Document.user_id == current_user.id)
        
        if status_filter:
            query = query.where(Document.status == status_filter)
        
        query = query.order_by(Document.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        documents = result.scalars().all()
        
        # Check which documents have analysis
        document_responses = []
        for doc in documents:
            # Check if analysis exists
            analysis_result = await db.execute(
                select(DocumentAnalysis).where(DocumentAnalysis.document_id == doc.id)
            )
            has_analysis = analysis_result.scalar_one_or_none() is not None
            
            document_responses.append(DocumentListResponse(
                id=str(doc.id),
                original_filename=doc.original_filename,
                file_size=doc.file_size,
                status=doc.status,
                language=doc.language,
                document_type=doc.document_type,
                created_at=doc.created_at.isoformat(),
                processing_completed_at=doc.processing_completed_at.isoformat() if doc.processing_completed_at else None,
                has_analysis=has_analysis
            ))
        
        return document_responses
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve documents: {str(e)}"
        )


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Get detailed information about a specific document"""
    
    try:
        # Get document
        result = await db.execute(
            select(Document).where(
                Document.id == document_id,
                Document.user_id == current_user.id
            )
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Get analysis if available
        analysis_result = await db.execute(
            select(DocumentAnalysis).where(DocumentAnalysis.document_id == document.id)
        )
        analysis = analysis_result.scalar_one_or_none()
        
        return DocumentDetailResponse(
            id=str(document.id),
            original_filename=document.original_filename,
            file_size=document.file_size,
            mime_type=document.mime_type,
            language=document.language,
            document_type=document.document_type,
            status=document.status,
            error_message=document.error_message,
            page_count=document.page_count,
            word_count=document.word_count,
            created_at=document.created_at.isoformat(),
            processing_started_at=document.processing_started_at.isoformat() if document.processing_started_at else None,
            processing_completed_at=document.processing_completed_at.isoformat() if document.processing_completed_at else None,
            analysis=analysis.to_dict() if analysis else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve document: {str(e)}"
        )


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Delete a document and its associated files"""
    
    try:
        # Get document
        result = await db.execute(
            select(Document).where(
                Document.id == document_id,
                Document.user_id == current_user.id
            )
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Delete file from filesystem
        file_path = Path(document.file_path)
        if file_path.exists():
            file_path.unlink()
        
        # Delete from database (cascades to analysis and clauses)
        await db.delete(document)
        await db.commit()
        
        return {"message": "Document deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete document: {str(e)}"
        )


@router.post("/{document_id}/reprocess")
async def reprocess_document(
    document_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_rate_limit(ai_analysis_limiter)),
    db: AsyncSession = Depends(get_async_session)
):
    """Reprocess a document for analysis"""
    
    try:
        # Get document
        result = await db.execute(
            select(Document).where(
                Document.id == document_id,
                Document.user_id == current_user.id
            )
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Check if file still exists
        if not Path(document.file_path).exists():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Document file no longer exists"
            )
        
        # Reset document status
        document.status = "uploaded"
        document.error_message = None
        document.processing_started_at = None
        document.processing_completed_at = None
        
        await db.commit()
        
        # Schedule background processing
        background_tasks.add_task(process_document_async, document_id)
        
        return {"message": "Document reprocessing started"}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reprocess document: {str(e)}"
        )


@router.post("/{document_id}/question", response_model=DocumentQuestionResponse)
async def ask_question(
    document_id: str,
    question_data: DocumentQuestionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Ask a question about a specific document"""
    
    try:
        # Get document and analysis
        result = await db.execute(
            select(Document).where(
                Document.id == document_id,
                Document.user_id == current_user.id
            )
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        if document.status != "analyzed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Document has not been analyzed yet"
            )
        
        # Get analysis
        analysis_result = await db.execute(
            select(DocumentAnalysis).where(DocumentAnalysis.document_id == document.id)
        )
        analysis = analysis_result.scalar_one_or_none()
        
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Document analysis not available"
            )
        
        # Generate answer using AI service
        orchestrator = DocumentAnalysisOrchestrator()
        answer = await orchestrator.answer_question(
            document, analysis, question_data.question, question_data.language
        )
        
        return DocumentQuestionResponse(
            question=question_data.question,
            answer=answer,
            language=question_data.language,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process question: {str(e)}"
        )


@router.get("/{document_id}/download")
async def download_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Download the original document file"""
    
    try:
        # Get document
        result = await db.execute(
            select(Document).where(
                Document.id == document_id,
                Document.user_id == current_user.id
            )
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Check if file exists
        file_path = Path(document.file_path)
        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document file not found"
            )
        
        return FileResponse(
            path=file_path,
            filename=document.original_filename,
            media_type=document.mime_type
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download document: {str(e)}"
        )


async def process_document_async(document_id: str):
    """Background task to process document"""
    try:
        # This would normally use dependency injection, but for background tasks
        # we need to create our own database session
        from app.core.database import async_engine
        from sqlalchemy.ext.asyncio import AsyncSession
        
        async with AsyncSession(async_engine) as db:
            # Get document
            result = await db.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()
            
            if not document:
                return
            
            # Update status to processing
            document.status = "processing"
            document.processing_started_at = datetime.utcnow()
            await db.commit()
            
            # Process document
            orchestrator = DocumentAnalysisOrchestrator()
            analysis = await orchestrator.process_document(document)
            
            # Save analysis
            db.add(analysis)
            await db.commit()
            
    except Exception as e:
        # Update document with error status
        async with AsyncSession(async_engine) as db:
            result = await db.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()
            
            if document:
                document.status = "error"
                document.error_message = str(e)
                await db.commit()