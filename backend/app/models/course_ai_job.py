"""Durable jobs for multi-pass AI course curriculum generation."""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class CourseAIJob(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "course_ai_jobs"
    __table_args__ = (
        Index("ix_course_ai_jobs_user_created", "user_id", "created_at"),
        Index("ix_course_ai_jobs_status_updated", "status", "updated_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="queued", server_default=text("'queued'"))
    stage: Mapped[str] = mapped_column(String(120), nullable=False, default="Queued", server_default=text("'Queued'"))
    progress: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))
    total_steps: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))
    source_filename: Mapped[str] = mapped_column(String(255), nullable=False, default="Pasted material", server_default=text("'Pasted material'"))
    source_text: Mapped[str] = mapped_column(Text, nullable=False)
    result: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    quality_report: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
