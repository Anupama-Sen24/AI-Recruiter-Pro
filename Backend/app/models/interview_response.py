import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Text, String, DateTime, func
from app.db.base import Base, UUIDMixin
from datetime import datetime

class InterviewResponse(Base, UUIDMixin):
    __tablename__ = "interview_responses"

    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("mock_interviews.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(50), nullable=False) # 'ai' or 'candidate'
    message: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    # Relationships
    interview: Mapped["MockInterview"] = relationship(back_populates="responses")
