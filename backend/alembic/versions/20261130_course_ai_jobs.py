"""Persist multi-pass AI course generation jobs."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20261130_course_ai_jobs"
down_revision = "20261127_exercise_submissions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "course_ai_jobs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="queued"),
        sa.Column("stage", sa.String(length=120), nullable=False, server_default="Queued"),
        sa.Column("progress", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_steps", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("source_filename", sa.String(length=255), nullable=False, server_default="Pasted material"),
        sa.Column("source_text", sa.Text(), nullable=False),
        sa.Column("result", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("quality_report", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_course_ai_jobs_user_created", "course_ai_jobs", ["user_id", "created_at"])
    op.create_index("ix_course_ai_jobs_status_updated", "course_ai_jobs", ["status", "updated_at"])


def downgrade() -> None:
    op.drop_index("ix_course_ai_jobs_status_updated", table_name="course_ai_jobs")
    op.drop_index("ix_course_ai_jobs_user_created", table_name="course_ai_jobs")
    op.drop_table("course_ai_jobs")
