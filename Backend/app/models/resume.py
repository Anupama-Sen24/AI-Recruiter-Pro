import uuid
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Text, Boolean, DateTime, Float
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
from app.db.base import Base, UUIDMixin

class Resume(Base, UUIDMixin):
    __tablename__ = "resumes"

    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id", ondelete="CASCADE"), index=True)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=True)
    parsed_data: Mapped[dict] = mapped_column(JSONB, nullable=True)
    is_parsed: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    parsed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    extracted_skills: Mapped[dict] = mapped_column(JSONB, nullable=True)
    skills_extracted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    embedding: Mapped[list[float]] = mapped_column(ARRAY(Float), nullable=True)
    
    # Relationships
    candidate: Mapped["Candidate"] = relationship(back_populates="resumes")
    summary: Mapped["ResumeSummary"] = relationship(back_populates="resume", uselist=False, cascade="all, delete-orphan")
