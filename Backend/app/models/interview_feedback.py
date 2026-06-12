import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Numeric, Text
from app.db.base import Base, UUIDMixin

class InterviewFeedback(Base, UUIDMixin):
    __tablename__ = "interview_feedback"

    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("mock_interviews.id", ondelete="CASCADE"), unique=True, index=True)
    communication_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    technical_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    detailed_feedback: Mapped[str] = mapped_column(Text, nullable=False)

    # Relationships
    interview: Mapped["MockInterview"] = relationship(back_populates="feedback")
