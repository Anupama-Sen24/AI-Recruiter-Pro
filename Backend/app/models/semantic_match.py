import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Numeric, String, Text
from app.db.base import Base, UUIDMixin

class SemanticMatch(Base, UUIDMixin):
    __tablename__ = "semantic_matches"

    # Deterministic XAI mappings
    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id", ondelete="CASCADE"), index=True)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("job_descriptions.id", ondelete="CASCADE"), index=True)
    matched_entity_type: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. "skill", "experience_chunk"
    candidate_text: Mapped[str] = mapped_column(Text, nullable=False)
    job_text: Mapped[str] = mapped_column(Text, nullable=False)
    similarity_score: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False)
