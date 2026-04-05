"""
ShopForge ORM Models — Analytics Layer
Tables: events, session_logs, metrics
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    BigInteger, Date, DateTime, ForeignKey, Integer,
    Numeric, String, Text, UniqueConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Event(Base):
    """
    Raw behavioral event stream. Every user action of interest is tracked here.
    This table is write-heavy and append-only — never update existing rows.

    Common event_type values:
        page_view | product_view | search | add_to_cart |
        remove_from_cart | checkout_started | purchase | review_submitted
    """
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"),
                                     primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"),
                                            nullable=False, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True,
        comment="NULL for anonymous events before login"
    )
    session_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, index=True,
                                                       comment="Browser session token from cookie")
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    entity_type: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True,
        comment="Type of entity this event relates to: product | order | category | page"
    )
    entity_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True,
                                                      comment="ID of the entity (product_id, order_id, etc.)")
    properties: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True,
        comment="JSON-serialized bag of additional event properties"
    )
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True,
                                                       comment="Supports both IPv4 and IPv6")
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    referrer_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    page_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime, nullable=False,
                                                   server_default=func.now(), index=True)

    # Relationships
    user: Mapped[Optional["User"]] = relationship("User", back_populates="events")


class SessionLog(Base):
    """
    Aggregated session summary record. One row per unique browser session.
    Computed from the raw events table after a session ends (30-minute inactivity).
    """
    __tablename__ = "session_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"),
                                            nullable=False, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"),
                                                    nullable=True)
    session_id: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    page_views: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    device_type: Mapped[Optional[str]] = mapped_column(String(20), nullable=True,
                                                        comment="desktop | mobile | tablet")
    country_code: Mapped[Optional[str]] = mapped_column(String(2), nullable=True,
                                                         comment="ISO 3166-1 alpha-2 country code")
    utm_source: Mapped[Optional[str]] = mapped_column(String(200), nullable=True,
                                                       comment="UTM source parameter e.g. google, newsletter")
    utm_medium: Mapped[Optional[str]] = mapped_column(String(200), nullable=True,
                                                       comment="UTM medium parameter e.g. cpc, email, organic")
    utm_campaign: Mapped[Optional[str]] = mapped_column(String(200), nullable=True,
                                                         comment="UTM campaign name")


class Metric(Base):
    """
    Pre-aggregated daily KPI metrics per tenant.
    Used to power dashboard charts without running expensive queries on raw events.

    Common metric_name values:
        revenue | orders_count | avg_order_value | new_users |
        returning_users | page_views | conversion_rate | cart_abandonment_rate
    """
    __tablename__ = "metrics"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "metric_date", "metric_name", "dimension_key",
            name="uq_metrics_tenant_date_name_dim"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    metric_date: Mapped[date] = mapped_column(Date, nullable=False, comment="Aggregation date in UTC")
    metric_name: Mapped[str] = mapped_column(String(100), nullable=False)
    metric_value: Mapped[Decimal] = mapped_column(Numeric(20, 4), nullable=False)
    dimension_key: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True,
        comment="Optional breakdown key for segmented metrics e.g. 'country:US', 'source:google'"
    )
