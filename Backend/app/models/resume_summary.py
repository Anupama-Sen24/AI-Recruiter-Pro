import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Text
from app.db.base import Base, UUIDMixin

class ResumeSummary(Base, UUIDMixin):
    __tablename__ = "resume_summaries"

    resume_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"), unique=True, index=True)
    summary_text: Mapped[str] = mapped_column(Text, nullable=False)

    # Relationships
    resume: Mapped["Resume"] = relationship(back_populates="summary")
