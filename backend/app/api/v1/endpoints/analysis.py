"""
Document analysis API endpoints
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.database import get_async_session
from app.core.security import get_current_user
from app.models.user import User
from app.models.document import Document
from app.models.analysis import DocumentAnalysis, Clause

router = APIRouter()

# Pydantic models
class AnalysisResponse(BaseModel):
    id: str
    document_id: str
    overall_risk_score: int
    risk_level: str
    confidence_score: float
    plain_language_summary: str
    recommendations: Optional[str]
    processing_time_seconds: Optional[float]
    ai_model_version: Optional[str]
    created_at: str
    clauses: List[dict]

class ClauseResponse(BaseModel):
    id: str
    clause_text: str
    clause_type: Optional[str]
    risk_score: int
    risk_factors: List[str]
    plain_language_explanation: str
    recommendations: Optional[str]
    position_in_document: int


@router.get("/{document_id}", response_model=AnalysisResponse)
async def get_document_analysis(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Get analysis results for a specific document"""
    
    try:
        # Verify document ownership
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
        
        # Get analysis
        analysis_result = await db.execute(
            select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
        )
        analysis = analysis_result.scalar_one_or_none()
        
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found for this document"
            )
        
        return AnalysisResponse(
            id=str(analysis.id),
            document_id=str(analysis.document_id),
            overall_risk_score=analysis.overall_risk_score,
            risk_level=analysis.risk_level,
            confidence_score=float(analysis.confidence_score),
            plain_language_summary=analysis.plain_language_summary,
            recommendations=analysis.recommendations,
            processing_time_seconds=float(analysis.processing_time_seconds) if analysis.processing_time_seconds else None,
            ai_model_version=analysis.ai_model_version,
            created_at=analysis.created_at.isoformat(),
            clauses=[clause.to_dict() for clause in analysis.clauses]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve analysis: {str(e)}"
        )


@router.get("/{document_id}/clauses", response_model=List[ClauseResponse])
async def get_document_clauses(
    document_id: str,
    clause_type: Optional[str] = None,
    min_risk_score: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Get clauses for a specific document with optional filtering"""
    
    try:
        # Verify document ownership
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
        
        # Get analysis
        analysis_result = await db.execute(
            select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
        )
        analysis = analysis_result.scalar_one_or_none()
        
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found for this document"
            )
        
        # Build query for clauses
        query = select(Clause).where(Clause.analysis_id == analysis.id)
        
        if clause_type:
            query = query.where(Clause.clause_type == clause_type)
        
        if min_risk_score is not None:
            query = query.where(Clause.risk_score >= min_risk_score)
        
        query = query.order_by(Clause.position_in_document)
        
        result = await db.execute(query)
        clauses = result.scalars().all()
        
        return [
            ClauseResponse(
                id=str(clause.id),
                clause_text=clause.clause_text,
                clause_type=clause.clause_type,
                risk_score=clause.risk_score,
                risk_factors=clause.risk_factors or [],
                plain_language_explanation=clause.plain_language_explanation,
                recommendations=clause.recommendations,
                position_in_document=clause.position_in_document
            )
            for clause in clauses
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve clauses: {str(e)}"
        )


@router.get("/{document_id}/summary")
async def get_analysis_summary(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session)
):
    """Get a summary of the document analysis"""
    
    try:
        # Verify document ownership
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
        
        # Get analysis
        analysis_result = await db.execute(
            select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
        )
        analysis = analysis_result.scalar_one_or_none()
        
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found for this document"
            )
        
        # Calculate clause statistics
        clauses = analysis.clauses
        total_clauses = len(clauses)
        
        risk_distribution = {
            "low": 0,
            "medium": 0,
            "high": 0,
            "critical": 0
        }
        
        clause_types = {}
        
        for clause in clauses:
            # Risk level distribution
            if clause.risk_score < 25:
                risk_distribution["low"] += 1
            elif clause.risk_score < 50:
                risk_distribution["medium"] += 1
            elif clause.risk_score < 75:
                risk_distribution["high"] += 1
            else:
                risk_distribution["critical"] += 1
            
            # Clause type distribution
            clause_type = clause.clause_type or "unknown"
            clause_types[clause_type] = clause_types.get(clause_type, 0) + 1
        
        return {
            "document_id": document_id,
            "document_name": document.original_filename,
            "overall_risk_score": analysis.overall_risk_score,
            "risk_level": analysis.risk_level,
            "confidence_score": float(analysis.confidence_score),
            "total_clauses": total_clauses,
            "risk_distribution": risk_distribution,
            "clause_types": clause_types,
            "key_recommendations": analysis.recommendations.split("\n") if analysis.recommendations else [],
            "processing_time": float(analysis.processing_time_seconds) if analysis.processing_time_seconds else None,
            "analysis_date": analysis.created_at.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate summary: {str(e)}"
        )