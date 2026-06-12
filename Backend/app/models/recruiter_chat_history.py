import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Text, String, DateTime, func
from app.db.base import Base, UUIDMixin
from datetime import datetime

class RecruiterChatHistory(Base, UUIDMixin):
    __tablename__ = "recruiter_chat_history"

    recruiter_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("recruiters.id", ondelete="CASCADE"), index=True)
    session_id: Mapped[str] = mapped_column(String(255), index=True, nullable=False) # Links messages to a specific conversation
    message_role: Mapped[str] = mapped_column(String(50), nullable=False) # 'user' or 'assistant'
    message_content: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    # Note: Can link back to recruiter if needed, but primarily used for RAG history filtering.
