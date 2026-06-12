import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey
from app.db.base import Base, UUIDMixin

class Application(Base, UUIDMixin):
    __tablename__ = "applications"

    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id", ondelete="CASCADE"), index=True)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("job_descriptions.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(50), default="Applied") # Applied, Screening, Interviewing, Rejected, Hired

    # Relationships
    candidate: Mapped["Candidate"] = relationship(back_populates="applications")
    job: Mapped["JobDescription"] = relationship(back_populates="applications")
    score: Mapped["CandidateScore"] = relationship(back_populates="application", uselist=False, cascade="all, delete-orphan")
