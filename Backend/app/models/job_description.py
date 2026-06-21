import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Text, Boolean, Float
from sqlalchemy.dialects.postgresql import ARRAY
from app.db.base import Base, UUIDMixin

class JobDescription(Base, UUIDMixin):
    __tablename__ = "job_descriptions"

    recruiter_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("recruiters.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=True)
    location: Mapped[str] = mapped_column(String(100), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    embedding: Mapped[list[float]] = mapped_column(ARRAY(Float), nullable=True)

    # Relationships
    recruiter: Mapped["Recruiter"] = relationship(back_populates="jobs")
    applications: Mapped[list["Application"]] = relationship(back_populates="job", cascade="all, delete-orphan")
    interview_questions: Mapped[list["InterviewQuestion"]] = relationship(back_populates="job", cascade="all, delete-orphan")
