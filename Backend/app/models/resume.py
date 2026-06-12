import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Text
from app.db.base import Base, UUIDMixin

class Resume(Base, UUIDMixin):
    __tablename__ = "resumes"

    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id", ondelete="CASCADE"), index=True)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=True)
    
    # Relationships
    candidate: Mapped["Candidate"] = relationship(back_populates="resumes")
    summary: Mapped["ResumeSummary"] = relationship(back_populates="resume", uselist=False, cascade="all, delete-orphan")
