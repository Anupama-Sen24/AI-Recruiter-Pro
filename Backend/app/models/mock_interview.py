import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, DateTime
from app.db.base import Base, UUIDMixin

class MockInterview(Base, UUIDMixin):
    __tablename__ = "mock_interviews"

    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id", ondelete="CASCADE"), index=True)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("job_descriptions.id", ondelete="CASCADE"), index=True)
    mode: Mapped[str] = mapped_column(String(50), nullable=False, default="Technical")
    difficulty: Mapped[str] = mapped_column(String(50), nullable=False, default="Intermediate")
    status: Mapped[str] = mapped_column(String(50), default="InProgress") # InProgress, Completed
    completed_at: Mapped[str] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    responses: Mapped[list["InterviewResponse"]] = relationship(back_populates="interview", cascade="all, delete-orphan")
    feedback: Mapped["InterviewFeedback"] = relationship(back_populates="interview", uselist=False, cascade="all, delete-orphan")
