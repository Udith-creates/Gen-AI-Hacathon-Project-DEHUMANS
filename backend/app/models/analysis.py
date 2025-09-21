"""
Document analysis database models
"""

import uuid
from decimal import Decimal
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Numeric, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class DocumentAnalysis(Base):
    """Document analysis model"""
    
    __tablename__ = "document_analyses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    overall_risk_score = Column(Integer, nullable=False)  # 0-100
    risk_level = Column(String(20), nullable=False, index=True)  # low, medium, high, critical
    confidence_score = Column(Numeric(3, 2), nullable=False)  # 0.00-1.00
    analysis_data = Column(JSON, nullable=False)  # Raw analysis data
    plain_language_summary = Column(Text, nullable=False)
    recommendations = Column(Text, nullable=True)
    
    # Processing metadata
    processing_time_seconds = Column(Numeric(5, 2), nullable=True)
    ai_model_version = Column(String(50), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="analysis")
    clauses = relationship("Clause", back_populates="analysis", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<DocumentAnalysis(id={self.id}, risk_score={self.overall_risk_score}, risk_level='{self.risk_level}')>"
    
    def to_dict(self):
        """Convert analysis to dictionary"""
        return {
            "id": str(self.id),
            "document_id": str(self.document_id),
            "overall_risk_score": self.overall_risk_score,
            "risk_level": self.risk_level,
            "confidence_score": float(self.confidence_score),
            "analysis_data": self.analysis_data,
            "plain_language_summary": self.plain_language_summary,
            "recommendations": self.recommendations,
            "processing_time_seconds": float(self.processing_time_seconds) if self.processing_time_seconds else None,
            "ai_model_version": self.ai_model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "clauses": [clause.to_dict() for clause in self.clauses] if self.clauses else [],
        }


class Clause(Base):
    """Individual clause analysis model"""
    
    __tablename__ = "clauses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    analysis_id = Column(UUID(as_uuid=True), ForeignKey("document_analyses.id", ondelete="CASCADE"), nullable=False)
    clause_text = Column(Text, nullable=False)
    clause_type = Column(String(100), nullable=True)  # payment, termination, liability, etc.
    risk_score = Column(Integer, nullable=False)  # 0-100
    risk_factors = Column(JSON, nullable=True)  # Array of risk factors
    plain_language_explanation = Column(Text, nullable=False)
    recommendations = Column(Text, nullable=True)
    position_in_document = Column(Integer, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    analysis = relationship("DocumentAnalysis", back_populates="clauses")
    
    def __repr__(self):
        return f"<Clause(id={self.id}, type='{self.clause_type}', risk_score={self.risk_score})>"
    
    def to_dict(self):
        """Convert clause to dictionary"""
        return {
            "id": str(self.id),
            "analysis_id": str(self.analysis_id),
            "clause_text": self.clause_text,
            "clause_type": self.clause_type,
            "risk_score": self.risk_score,
            "risk_factors": self.risk_factors or [],
            "plain_language_explanation": self.plain_language_explanation,
            "recommendations": self.recommendations,
            "position_in_document": self.position_in_document,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
