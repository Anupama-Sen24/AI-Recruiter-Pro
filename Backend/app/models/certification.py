import uuid
from datetime import date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Date
from app.db.base import Base, UUIDMixin

class Certification(Base, UUIDMixin):
    __tablename__ = "certifications"

    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    issuing_organization: Mapped[str] = mapped_column(String(255), nullable=True)
    issue_date: Mapped[date] = mapped_column(Date, nullable=True)
    expiration_date: Mapped[date] = mapped_column(Date, nullable=True)
    credential_id: Mapped[str] = mapped_column(String(100), nullable=True)

    # Relationships
    candidate: Mapped["Candidate"] = relationship(back_populates="certifications")
