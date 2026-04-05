"""
Models package — re-exports all ORM models and Base for Alembic auto-detection.
"""
from app.database import Base  # noqa: F401

from app.models.user import Tenant, Role, Permission, RolePermission, User  # noqa: F401
from app.models.product import Category, Tag, ProductTag, Product  # noqa: F401
from app.models.order import Order, OrderItem, Payment, Shipment  # noqa: F401
from app.models.analytics import Event, SessionLog, Metric  # noqa: F401

__all__ = [
    "Base",
    # Identity
    "Tenant", "Role", "Permission", "RolePermission", "User",
    # Catalog
    "Category", "Tag", "ProductTag", "Product",
    # Commerce
    "Order", "OrderItem", "Payment", "Shipment",
    # Analytics
    "Event", "SessionLog", "Metric",
]
