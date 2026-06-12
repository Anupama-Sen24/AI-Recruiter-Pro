import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Text
from app.db.base import Base, UUIDMixin

class InterviewQuestion(Base, UUIDMixin):
    __tablename__ = "interview_questions"

    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("job_descriptions.id", ondelete="CASCADE"), index=True)
    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id", ondelete="CASCADE"), nullable=True, index=True) # Optional if generic
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    expected_answer_hints: Mapped[str] = mapped_column(Text, nullable=True)

    # Relationships
    job: Mapped["JobDescription"] = relationship(back_populates="interview_questions")
