from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Boolean
from app.db.base import Base, UUIDMixin

class User(Base, UUIDMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False) # e.g., 'candidate', 'recruiter', 'admin'
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    candidate_profile: Mapped["Candidate"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    recruiter_profile: Mapped["Recruiter"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
