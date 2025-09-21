"""
User session database models
"""

import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class UserSession(Base):
    """User session model for chat conversations"""
    
    __tablename__ = "user_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=True)
    session_data = Column(JSON, nullable=False, default=dict)
    messages = Column(JSON, nullable=False, default=list)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    document = relationship("Document", back_populates="sessions")
    
    def __repr__(self):
        return f"<UserSession(id={self.id}, user_id={self.user_id}, document_id={self.document_id})>"
    
    def to_dict(self):
        """Convert session to dictionary"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "document_id": str(self.document_id) if self.document_id else None,
            "session_data": self.session_data,
            "messages": self.messages,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "last_activity": self.last_activity.isoformat() if self.last_activity else None,
        }
    
    def add_message(self, role: str, content: str, message_id: str = None):
        """Add a message to the session"""
        if message_id is None:
            message_id = str(uuid.uuid4())
        
        message = {
            "id": message_id,
            "role": role,
            "content": content,
            "timestamp": func.now().isoformat()
        }
        
        if not self.messages:
            self.messages = []
        self.messages.append(message)
        
        return message_id
    
    def get_message_count(self) -> int:
        """Get total number of messages"""
        return len(self.messages) if self.messages else 0
    
    def get_conversation_context(self, max_messages: int = 10) -> list:
        """Get recent conversation context"""
        if not self.messages:
            return []
        
        # Return last N messages for context
        return self.messages[-max_messages:] if len(self.messages) > max_messages else self.messages
