import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, JSON
from app.db.base import Base, UUIDMixin

class SkillGap(Base, UUIDMixin):
    __tablename__ = "skill_gaps"

    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id", ondelete="CASCADE"), index=True)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("job_descriptions.id", ondelete="CASCADE"), index=True)
    missing_skills: Mapped[dict] = mapped_column(JSON, nullable=True)
    transferable_skills: Mapped[dict] = mapped_column(JSON, nullable=True)
    met_skills: Mapped[dict] = mapped_column(JSON, nullable=True)
    recommended_courses: Mapped[dict] = mapped_column(JSON, nullable=True)
    learning_roadmap: Mapped[dict] = mapped_column(JSON, nullable=True)
