"""Create analytics tables

Revision ID: 005
Revises: 004
Create Date: 2024-01-10 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "005"
down_revision = "004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # --- events (raw analytics stream) ---
    op.create_table(
        "events",
        sa.Column("id", sa.BigInteger().with_variant(sa.Integer(), "sqlite"), primary_key=True, autoincrement=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
                  comment="NULL for anonymous/guest events"),
        sa.Column("session_id", sa.String(length=128), nullable=True,
                  comment="Browser session identifier (from cookie)"),
        sa.Column("event_type", sa.String(length=100), nullable=False,
                  comment="Event name: page_view | add_to_cart | purchase | search | click"),
        sa.Column("entity_type", sa.String(length=50), nullable=True,
                  comment="The entity this event relates to: product | order | category"),
        sa.Column("entity_id", sa.Integer(), nullable=True, comment="FK to the related entity id"),
        sa.Column("properties", sa.Text(), nullable=True, comment="JSON blob of additional event properties"),
        sa.Column("ip_address", sa.String(length=45), nullable=True, comment="IPv4 or IPv6"),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("referrer_url", sa.Text(), nullable=True),
        sa.Column("page_url", sa.Text(), nullable=True),
        sa.Column("occurred_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("ix_events_tenant_id", "events", ["tenant_id"])
    op.create_index("ix_events_user_id", "events", ["user_id"])
    op.create_index("ix_events_session_id", "events", ["session_id"])
    op.create_index("ix_events_event_type", "events", ["event_type"])
    op.create_index("ix_events_occurred_at", "events", ["occurred_at"])

    # --- session_logs (aggregated session summary) ---
    op.create_table(
        "session_logs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("session_id", sa.String(length=128), nullable=False, unique=True),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.Column("ended_at", sa.DateTime(), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("page_views", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("device_type", sa.String(length=20), nullable=True,
                  comment="desktop | mobile | tablet"),
        sa.Column("country_code", sa.String(length=2), nullable=True),
        sa.Column("utm_source", sa.String(length=200), nullable=True),
        sa.Column("utm_medium", sa.String(length=200), nullable=True),
        sa.Column("utm_campaign", sa.String(length=200), nullable=True),
    )
    op.create_index("ix_session_logs_tenant_id", "session_logs", ["tenant_id"])
    op.create_index("ix_session_logs_started_at", "session_logs", ["started_at"])

    # --- metrics (pre-aggregated daily KPIs) ---
    op.create_table(
        "metrics",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("metric_date", sa.Date(), nullable=False, comment="Aggregation date (UTC)"),
        sa.Column("metric_name", sa.String(length=100), nullable=False,
                  comment="KPI name: revenue | orders_count | new_users | page_views | conversion_rate"),
        sa.Column("metric_value", sa.Numeric(precision=20, scale=4), nullable=False),
        sa.Column("dimension_key", sa.String(length=100), nullable=True,
                  comment="Optional breakdown dimension e.g. country:US or source:google"),
        sa.UniqueConstraint("tenant_id", "metric_date", "metric_name", "dimension_key",
                            name="uq_metrics_tenant_date_name_dim"),
    )
    op.create_index("ix_metrics_tenant_date", "metrics", ["tenant_id", "metric_date"])


def downgrade() -> None:
    op.drop_table("metrics")
    op.drop_table("session_logs")
    op.drop_table("events")
