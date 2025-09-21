"""
Document database models
"""

import uuid
from sqlalchemy import Column, String, Integer, DateTime, Enum, ForeignKey, Text, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Document(Base):
    """Document model"""
    
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    mime_type = Column(String(100), nullable=False)
    language = Column(String(10), nullable=False, default="en")
    document_type = Column(String(100), nullable=True)  # contract, agreement, etc.
    status = Column(
        Enum("uploaded", "processing", "analyzed", "error", name="document_status_enum"),
        nullable=False,
        default="uploaded",
        index=True
    )
    processing_started_at = Column(DateTime(timezone=True), nullable=True)
    processing_completed_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)
    
    # File metadata
    file_hash = Column(String(64), nullable=True, index=True)  # SHA-256 hash
    encryption_key = Column(String(255), nullable=True)  # For encrypted storage
    
    # Processing metadata
    extracted_text = Column(Text, nullable=True)
    page_count = Column(Integer, nullable=True)
    word_count = Column(Integer, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="documents")
    analysis = relationship("DocumentAnalysis", back_populates="document", uselist=False, cascade="all, delete-orphan")
    sessions = relationship("UserSession", back_populates="document")
    
    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.original_filename}', status='{self.status}')>"
    
    def to_dict(self):
        """Convert document to dictionary"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "original_filename": self.original_filename,
            "file_size": self.file_size,
            "mime_type": self.mime_type,
            "language": self.language,
            "document_type": self.document_type,
            "status": self.status,
            "processing_started_at": self.processing_started_at.isoformat() if self.processing_started_at else None,
            "processing_completed_at": self.processing_completed_at.isoformat() if self.processing_completed_at else None,
            "error_message": self.error_message,
            "page_count": self.page_count,
            "word_count": self.word_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @property
    def is_processing(self) -> bool:
        """Check if document is currently being processed"""
        return self.status == "processing"
    
    @property
    def is_analyzed(self) -> bool:
        """Check if document has been analyzed"""
        return self.status == "analyzed" and self.analysis is not None
    
    @property
    def has_error(self) -> bool:
        """Check if document processing failed"""
        return self.status == "error"
    
    def get_file_extension(self) -> str:
        """Get file extension from filename"""
        return self.original_filename.split('.')[-1].lower() if '.' in self.original_filename else ''
    
    def is_pdf(self) -> bool:
        """Check if document is a PDF"""
        return self.mime_type == "application/pdf" or self.get_file_extension() == "pdf"
    
    def is_docx(self) -> bool:
        """Check if document is a DOCX"""
        return (self.mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document" 
                or self.get_file_extension() == "docx")
    
    def is_image(self) -> bool:
        """Check if document is an image"""
        return self.mime_type.startswith("image/") or self.get_file_extension() in ["jpg", "jpeg", "png"]
