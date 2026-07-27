"""Initial FIOS schema — users, economic releases, news articles."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), unique=True, nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255)),
        sa.Column("role", sa.String(50), default="trader"),
        sa.Column("is_active", sa.Boolean(), default=True),
        sa.Column("created_at", sa.DateTime()),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_table(
        "economic_releases",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("event_name", sa.String(255), nullable=False),
        sa.Column("country", sa.String(100)),
        sa.Column("currency", sa.String(10)),
        sa.Column("category", sa.String(100)),
        sa.Column("previous", sa.String(50)),
        sa.Column("forecast", sa.String(50)),
        sa.Column("actual", sa.String(50)),
        sa.Column("impact", sa.String(20)),
        sa.Column("release_time", sa.DateTime()),
        sa.Column("source", sa.String(100)),
        sa.Column("created_at", sa.DateTime()),
    )
    op.create_table(
        "news_articles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("source", sa.String(255)),
        sa.Column("url", sa.Text()),
        sa.Column("category", sa.String(100)),
        sa.Column("impact_score", sa.String(20)),
        sa.Column("summary", sa.Text()),
        sa.Column("published_at", sa.DateTime()),
        sa.Column("created_at", sa.DateTime()),
    )


def downgrade():
    op.drop_table("news_articles")
    op.drop_table("economic_releases")
    op.drop_table("users")
