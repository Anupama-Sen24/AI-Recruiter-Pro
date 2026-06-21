import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Numeric, Text, UniqueConstraint
from app.db.base import Base, UUIDMixin

class CandidateScore(Base, UUIDMixin):
    __tablename__ = "candidate_scores"

    application_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("applications.id", ondelete="CASCADE"), unique=True, index=True)
    overall_match_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, index=True)
    skill_match_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    experience_match_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    projects_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    education_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    certifications_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    achievements_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=True)
    llm_justification: Mapped[str] = mapped_column(Text, nullable=True)

    # Relationships
    application: Mapped["Application"] = relationship(back_populates="score")
