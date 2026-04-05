"""
ShopForge ORM Models — Product Catalog Layer
Tables: categories, tags, products, product_tags
"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, Integer,
    Numeric, String, Text, UniqueConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Category(Base):
    """
    Hierarchical product category tree.
    parent_id=NULL means this is a top-level/root category.
    Supports unlimited nesting depth via the adjacency list pattern.
    """
    __tablename__ = "categories"
    __table_args__ = (
        UniqueConstraint("tenant_id", "slug", name="uq_categories_tenant_slug"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"),
                                            nullable=False, index=True)
    parent_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True,
        comment="NULL = root category; populated = subcategory pointing to its parent"
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0,
                                             comment="Display ordering within the same parent level")
    is_visible: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Self-referential relationships
    children: Mapped[List["Category"]] = relationship("Category", back_populates="parent")
    parent: Mapped[Optional["Category"]] = relationship("Category", back_populates="children", remote_side="Category.id")

    # Product relationship
    products: Mapped[List["Product"]] = relationship("Product", back_populates="category")


class Tag(Base):
    """
    Flexible product labels for search, filtering, and marketing segmentation.
    e.g. 'sale', 'new-arrival', 'bestseller', 'fragile'
    """
    __tablename__ = "tags"
    __table_args__ = (
        UniqueConstraint("tenant_id", "name", name="uq_tags_tenant_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    color_hex: Mapped[Optional[str]] = mapped_column(String(7), nullable=True,
                                                      comment="Hex color code for UI badge, e.g. #FF5733")

    # Many-to-many with Product
    products: Mapped[List["Product"]] = relationship(
        "Product", secondary="product_tags", back_populates="tags"
    )


class ProductTag(Base):
    """Join table: products ↔ tags (Many-to-Many)."""
    __tablename__ = "product_tags"

    product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id", ondelete="CASCADE"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)


class Product(Base):
    """
    The core product entity in the catalog.
    Supports physical and digital products with pricing, inventory, and SEO fields.

    Status lifecycle:
        draft → active (visible in store) → archived (hidden, kept for order history)
    """
    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("tenant_id", "sku", name="uq_products_tenant_sku"),
        CheckConstraint("price >= 0", name="ck_products_price_positive"),
        CheckConstraint("stock_quantity >= 0", name="ck_products_stock_non_negative"),
        CheckConstraint("status IN ('draft', 'active', 'archived')", name="ck_products_status_valid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"),
                                            nullable=False, index=True)
    category_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True
    )
    sku: Mapped[str] = mapped_column(String(100), nullable=False,
                                      comment="Stock Keeping Unit — unique identifier per tenant")
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    slug: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    compare_at_price: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True,
        comment="Original price shown as strikethrough for sale items"
    )
    cost_price: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True,
        comment="Internal cost price — used for gross profit margin reporting"
    )
    stock_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    weight_grams: Mapped[Optional[int]] = mapped_column(Integer, nullable=True,
                                                         comment="Used for shipping rate calculation")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft", index=True)
    is_digital: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False,
                                              comment="Digital products have no physical inventory or shipping")
    requires_shipping: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    meta_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="SEO title tag")
    meta_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="SEO meta description")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    category: Mapped[Optional["Category"]] = relationship("Category", back_populates="products")
    tags: Mapped[List["Tag"]] = relationship("Tag", secondary="product_tags", back_populates="products")
    order_items: Mapped[List["OrderItem"]] = relationship("OrderItem", back_populates="product")
