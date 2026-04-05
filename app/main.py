"""
FastAPI application entry point — ShopForge SaaS API
"""
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional

from app.config import get_settings
from app.database import get_db, engine, Base
from app.models import (
    Tenant, User, Product, Category, Tag,
    Order, OrderItem, Payment, Shipment,
    Event, Metric,
)

settings = get_settings()

# Create all tables on startup (for local dev without running Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## ShopForge SaaS API

    A multi-tenant SaaS e-commerce backend with:
    - **Tenant** management
    - **Product** catalog with categories and tags
    - **Order** management with payments and shipments
    - **Analytics** events and metrics

    This is a **sample repository** designed to test the Repo2Data AI schema discovery agent.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# Health & Info
# =============================================================================

@app.get("/health", tags=["System"])
def health_check():
    """API health check endpoint."""
    return {"status": "ok", "version": settings.APP_VERSION}


@app.get("/", tags=["System"])
def root():
    """Root endpoint with API overview."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "tables": [
            "tenants", "roles", "permissions", "role_permissions",
            "users", "categories", "tags", "products", "product_tags",
            "orders", "order_items", "payments", "shipments",
            "events", "session_logs", "metrics",
        ],
    }


# =============================================================================
# Tenants
# =============================================================================

@app.get("/tenants", tags=["Tenants"])
def list_tenants(db: Session = Depends(get_db)):
    """List all tenants."""
    tenants = db.query(Tenant).all()
    return [
        {
            "id": t.id, "name": t.name, "slug": t.slug,
            "plan": t.plan, "is_active": t.is_active,
            "max_products": t.max_products,
        }
        for t in tenants
    ]


@app.get("/tenants/{tenant_id}", tags=["Tenants"])
def get_tenant(tenant_id: int, db: Session = Depends(get_db)):
    """Get a specific tenant by ID."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return {"id": tenant.id, "name": tenant.name, "slug": tenant.slug, "plan": tenant.plan}


# =============================================================================
# Users
# =============================================================================

@app.get("/users", tags=["Users"])
def list_users(
    tenant_id: Optional[int] = Query(None, description="Filter by tenant"),
    db: Session = Depends(get_db),
):
    """List users, optionally filtered by tenant."""
    q = db.query(User)
    if tenant_id:
        q = q.filter(User.tenant_id == tenant_id)
    users = q.all()
    return [
        {
            "id": u.id, "tenant_id": u.tenant_id, "email": u.email,
            "username": u.username, "first_name": u.first_name,
            "last_name": u.last_name, "is_active": u.is_active,
            "is_verified": u.is_verified,
        }
        for u in users
    ]


# =============================================================================
# Products
# =============================================================================

@app.get("/products", tags=["Products"])
def list_products(
    tenant_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None, description="Filter by status: draft | active | archived"),
    category_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """List products with optional filters."""
    q = db.query(Product)
    if tenant_id:
        q = q.filter(Product.tenant_id == tenant_id)
    if status:
        q = q.filter(Product.status == status)
    if category_id:
        q = q.filter(Product.category_id == category_id)
    products = q.all()
    return [
        {
            "id": p.id, "tenant_id": p.tenant_id, "sku": p.sku,
            "name": p.name, "price": float(p.price),
            "stock_quantity": p.stock_quantity, "status": p.status,
            "category_id": p.category_id,
        }
        for p in products
    ]


@app.get("/products/{product_id}", tags=["Products"])
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get full product details including tags."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return {
        "id": product.id,
        "sku": product.sku,
        "name": product.name,
        "description": product.description,
        "price": float(product.price),
        "compare_at_price": float(product.compare_at_price) if product.compare_at_price else None,
        "stock_quantity": product.stock_quantity,
        "status": product.status,
        "is_digital": product.is_digital,
        "tags": [{"id": t.id, "name": t.name, "color_hex": t.color_hex} for t in product.tags],
    }


# =============================================================================
# Categories
# =============================================================================

@app.get("/categories", tags=["Catalog"])
def list_categories(
    tenant_id: Optional[int] = Query(None),
    parent_id: Optional[int] = Query(None, description="Get subcategories of a parent"),
    db: Session = Depends(get_db),
):
    """List categories. Omit parent_id to get root categories."""
    q = db.query(Category)
    if tenant_id:
        q = q.filter(Category.tenant_id == tenant_id)
    if parent_id is not None:
        q = q.filter(Category.parent_id == parent_id)
    else:
        q = q.filter(Category.parent_id == None)  # noqa: E711
    return [
        {"id": c.id, "name": c.name, "slug": c.slug, "parent_id": c.parent_id,
         "sort_order": c.sort_order, "is_visible": c.is_visible}
        for c in q.all()
    ]


# =============================================================================
# Orders
# =============================================================================

@app.get("/orders", tags=["Orders"])
def list_orders(
    tenant_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """List orders with optional filters."""
    q = db.query(Order)
    if tenant_id:
        q = q.filter(Order.tenant_id == tenant_id)
    if status:
        q = q.filter(Order.status == status)
    if user_id:
        q = q.filter(Order.user_id == user_id)
    orders = q.order_by(Order.placed_at.desc()).all()
    return [
        {
            "id": o.id, "order_number": o.order_number, "status": o.status,
            "total_amount": float(o.total_amount), "currency": o.currency,
            "user_id": o.user_id, "placed_at": o.placed_at.isoformat(),
        }
        for o in orders
    ]


@app.get("/orders/{order_id}", tags=["Orders"])
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get full order details including items, payments, and shipments."""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {
        "id": order.id,
        "order_number": order.order_number,
        "status": order.status,
        "total_amount": float(order.total_amount),
        "currency": order.currency,
        "placed_at": order.placed_at.isoformat(),
        "items": [
            {
                "id": i.id, "product_name": i.product_name,
                "product_sku": i.product_sku, "unit_price": float(i.unit_price),
                "quantity": i.quantity, "line_total": float(i.line_total),
            }
            for i in order.items
        ],
        "payments": [
            {"id": p.id, "provider": p.provider, "status": p.status,
             "amount": float(p.amount), "paid_at": p.paid_at.isoformat() if p.paid_at else None}
            for p in order.payments
        ],
        "shipments": [
            {"id": s.id, "carrier": s.carrier, "tracking_number": s.tracking_number,
             "status": s.status, "shipped_at": s.shipped_at.isoformat() if s.shipped_at else None}
            for s in order.shipments
        ],
    }


# =============================================================================
# Analytics
# =============================================================================

@app.get("/analytics/events", tags=["Analytics"])
def list_events(
    tenant_id: Optional[int] = Query(None),
    event_type: Optional[str] = Query(None),
    limit: int = Query(50, le=500),
    db: Session = Depends(get_db),
):
    """List recent analytics events."""
    q = db.query(Event)
    if tenant_id:
        q = q.filter(Event.tenant_id == tenant_id)
    if event_type:
        q = q.filter(Event.event_type == event_type)
    events = q.order_by(Event.occurred_at.desc()).limit(limit).all()
    return [
        {
            "id": e.id, "tenant_id": e.tenant_id, "user_id": e.user_id,
            "event_type": e.event_type, "entity_type": e.entity_type,
            "entity_id": e.entity_id, "session_id": e.session_id,
            "occurred_at": e.occurred_at.isoformat(),
        }
        for e in events
    ]


@app.get("/analytics/metrics", tags=["Analytics"])
def list_metrics(
    tenant_id: Optional[int] = Query(None),
    metric_name: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """List aggregated daily metrics."""
    q = db.query(Metric)
    if tenant_id:
        q = q.filter(Metric.tenant_id == tenant_id)
    if metric_name:
        q = q.filter(Metric.metric_name == metric_name)
    metrics = q.order_by(Metric.metric_date.desc()).all()
    return [
        {
            "id": m.id, "tenant_id": m.tenant_id,
            "metric_date": m.metric_date.isoformat(),
            "metric_name": m.metric_name,
            "metric_value": float(m.metric_value),
            "dimension_key": m.dimension_key,
        }
        for m in metrics
    ]


# =============================================================================
# Schema introspection (useful for Repo2Data AI testing)
# =============================================================================

@app.get("/schema/tables", tags=["Schema"])
def list_schema_tables(db: Session = Depends(get_db)):
    """Return all table names in the database — useful for Repo2Data AI validation."""
    result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"))
    tables = [row[0] for row in result]
    return {"tables": tables, "count": len(tables)}
