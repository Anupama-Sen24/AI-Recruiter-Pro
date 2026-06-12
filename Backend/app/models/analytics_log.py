from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from app.db.base import Base, UUIDMixin
from datetime import datetime

class AnalyticsLog(Base, UUIDMixin):
    __tablename__ = "analytics_logs"

    event_type: Mapped[str] = mapped_column(String(100), index=True, nullable=False) # e.g. "resume_uploaded", "job_posted", "interview_completed"
    event_data: Mapped[dict] = mapped_column(JSONB, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), index=True)
