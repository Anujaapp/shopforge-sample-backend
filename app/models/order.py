"""
ShopForge ORM Models — Commerce Layer
Tables: orders, order_items, payments, shipments
"""
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import (
    Boolean, CheckConstraint, Date, DateTime, ForeignKey, Integer,
    Numeric, String, Text, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Order(Base):
    """
    Customer purchase orders. Supports both authenticated users and guest checkout.
    Shipping address is denormalized (copied at order time) to ensure immutability
    even if the user later changes their address.
    """
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_orders_total_positive"),
        CheckConstraint(
            "status IN ('pending','confirmed','processing','shipped','delivered','cancelled','refunded')",
            name="ck_orders_status_valid"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"),
                                            nullable=False, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True,
        comment="NULL for guest checkout orders"
    )
    order_number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True,
                                               comment="Human-readable order reference e.g. ORD-2024-00001")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="pending", index=True)

    # Financial columns
    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False,
                                               comment="Sum of line items before discounts and tax")
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    shipping_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD",
                                           comment="ISO 4217 currency code")

    # Shipping address snapshot (immutable copy at order time)
    shipping_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    shipping_address_line1: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    shipping_address_line2: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    shipping_city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    shipping_state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    shipping_postal_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    shipping_country: Mapped[Optional[str]] = mapped_column(String(2), nullable=True,
                                                             comment="ISO 3166-1 alpha-2 country code")

    customer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True,
                                                           comment="Customer-visible notes at checkout")
    internal_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True,
                                                           comment="Internal admin notes — not visible to customer")
    placed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped[Optional["User"]] = relationship("User", back_populates="orders")
    items: Mapped[List["OrderItem"]] = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payments: Mapped[List["Payment"]] = relationship("Payment", back_populates="order", cascade="all, delete-orphan")
    shipments: Mapped[List["Shipment"]] = relationship("Shipment", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    """
    A single line item within an order.
    Product details are snapshotted at creation time so historical orders
    remain accurate even if the product is later edited or deleted.
    """
    __tablename__ = "order_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_order_items_qty_positive"),
        CheckConstraint("unit_price >= 0", name="ck_order_items_price_positive"),
        CheckConstraint("discount_percent BETWEEN 0 AND 100", name="ck_order_items_discount_valid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(Integer, ForeignKey("orders.id", ondelete="CASCADE"),
                                           nullable=False, index=True)
    product_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("products.id", ondelete="SET NULL"), nullable=True, index=True,
        comment="May be NULL if product was deleted; snapshot data still preserved"
    )
    # Immutable product snapshot
    product_name: Mapped[str] = mapped_column(String(500), nullable=False)
    product_sku: Mapped[str] = mapped_column(String(100), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False,
                                                 comment="Price per unit at time of order")
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    discount_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("0.00"))
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False,
                                                 comment="unit_price * quantity * (1 - discount_percent/100)")

    # Relationships
    order: Mapped["Order"] = relationship("Order", back_populates="items")
    product: Mapped[Optional["Product"]] = relationship("Product", back_populates="order_items")


class Payment(Base):
    """
    Payment transaction record for an order.
    An order may have multiple payment attempts before a successful capture.
    """
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending','authorized','captured','failed','refunded')",
            name="ck_payments_status_valid"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(Integer, ForeignKey("orders.id", ondelete="CASCADE"),
                                           nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(50), nullable=False,
                                           comment="Payment gateway: stripe | paypal | square | manual")
    provider_transaction_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True, comment="External transaction ID from the payment gateway"
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", index=True)
    payment_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True,
                                                           comment="card | bank_transfer | wallet | cod")
    card_last4: Mapped[Optional[str]] = mapped_column(String(4), nullable=True,
                                                       comment="Last 4 digits of card — never store full PAN")
    failure_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    order: Mapped["Order"] = relationship("Order", back_populates="payments")


class Shipment(Base):
    """
    Fulfilment / shipment record for an order.
    An order may have multiple shipments (e.g. partial fulfilment).
    """
    __tablename__ = "shipments"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending','packed','in_transit','out_for_delivery','delivered','failed')",
            name="ck_shipments_status_valid"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(Integer, ForeignKey("orders.id", ondelete="CASCADE"),
                                           nullable=False, index=True)
    carrier: Mapped[Optional[str]] = mapped_column(String(100), nullable=True,
                                                    comment="Shipping carrier: FedEx | UPS | DHL | USPS | local")
    tracking_number: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    tracking_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="pending")
    weight_grams: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    estimated_delivery_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    shipped_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    order: Mapped["Order"] = relationship("Order", back_populates="shipments")
