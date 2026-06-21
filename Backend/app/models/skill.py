from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String
from app.db.base import Base, UUIDMixin

class Skill(Base, UUIDMixin):
    __tablename__ = "skills"

    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="uncategorized",
        server_default="uncategorized",
        index=True,
    )

    # Relationships
    candidate_skills: Mapped[list["CandidateSkill"]] = relationship(back_populates="skill", cascade="all, delete-orphan")
