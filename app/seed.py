"""
Seed script — populates the SQLite database with sample data.
Run after the FastAPI app has created the tables (or after `alembic upgrade head`).

Usage:
    python -m app.seed
"""
from datetime import datetime, date
from decimal import Decimal

from app.database import SessionLocal, engine, Base
from app.models import (
    Tenant, Role, Permission, RolePermission, User,
    Category, Tag, ProductTag, Product,
    Order, OrderItem, Payment, Shipment,
    Event, SessionLog, Metric,
)

# Create all tables
Base.metadata.create_all(bind=engine)


def seed():
    db = SessionLocal()
    try:
        # Skip if already seeded
        if db.query(Tenant).count() > 0:
            print("Database already seeded — skipping.")
            return

        print("Seeding database...")

        # ── Tenants ──────────────────────────────────────────────────────────
        t1 = Tenant(name="Acme Electronics",    slug="acme-electronics",  plan="pro",        max_products=500)
        t2 = Tenant(name="Urban Threads Co.",   slug="urban-threads",     plan="starter",    max_products=200)
        t3 = Tenant(name="Green Leaf Organics", slug="green-leaf",        plan="enterprise", max_products=5000)
        t4 = Tenant(name="Demo Store",          slug="demo",              plan="free",       max_products=100)
        db.add_all([t1, t2, t3, t4])
        db.flush()

        # ── Roles ─────────────────────────────────────────────────────────────
        r_owner  = Role(tenant_id=t1.id, name="owner",    description="Full access",                    is_system=True)
        r_admin  = Role(tenant_id=t1.id, name="admin",    description="Store admin",                    is_system=True)
        r_staff  = Role(tenant_id=t1.id, name="staff",    description="Warehouse staff",               is_system=True)
        r_cust   = Role(tenant_id=t1.id, name="customer", description="Regular customer",               is_system=True)
        r2_owner = Role(tenant_id=t2.id, name="owner",    description="Full access",                    is_system=True)
        r2_cust  = Role(tenant_id=t2.id, name="customer", description="Customer",                       is_system=True)
        db.add_all([r_owner, r_admin, r_staff, r_cust, r2_owner, r2_cust])
        db.flush()

        # ── Permissions ───────────────────────────────────────────────────────
        perms_data = [
            ("products:create",  "Create new products",      "products",  "create"),
            ("products:read",    "View product catalog",     "products",  "read"),
            ("products:update",  "Edit existing products",   "products",  "update"),
            ("products:delete",  "Delete products",          "products",  "delete"),
            ("orders:read",      "View orders",              "orders",    "read"),
            ("orders:update",    "Update order status",      "orders",    "update"),
            ("orders:refund",    "Issue refunds",            "orders",    "delete"),
            ("users:read",       "View user list",           "users",     "read"),
            ("reports:read",     "View analytics reports",  "reports",   "read"),
            ("reports:export",   "Export report data",      "reports",   "export"),
        ]
        perms = [Permission(code=c, description=d, resource=r, action=a) for c, d, r, a in perms_data]
        db.add_all(perms)
        db.flush()

        # owner gets all permissions
        for p in perms:
            db.add(RolePermission(role_id=r_owner.id, permission_id=p.id))

        # ── Users ─────────────────────────────────────────────────────────────
        u1 = User(tenant_id=t1.id, role_id=r_owner.id, email="alice@acme.com",    username="alice",
                  hashed_password="$2b$12$hash1", first_name="Alice",   last_name="Johnson",
                  is_active=True, is_verified=True)
        u2 = User(tenant_id=t1.id, role_id=r_admin.id, email="bob@acme.com",     username="bob.mgr",
                  hashed_password="$2b$12$hash2", first_name="Bob",     last_name="Martinez",
                  is_active=True, is_verified=True)
        u3 = User(tenant_id=t1.id, role_id=r_cust.id,  email="diana@example.com",username="diana_c",
                  hashed_password="$2b$12$hash4", first_name="Diana",   last_name="Lee",
                  is_active=True, is_verified=True)
        u4 = User(tenant_id=t2.id, role_id=r2_owner.id,email="founder@threads.co",username="founder",
                  hashed_password="$2b$12$hash6", first_name="Sara",    last_name="Chen",
                  is_active=True, is_verified=True)
        u5 = User(tenant_id=t2.id, role_id=r2_cust.id, email="customer1@gmail.com",username="fashfan1",
                  hashed_password="$2b$12$hash8", first_name="Priya",   last_name="Nair",
                  is_active=True, is_verified=True)
        db.add_all([u1, u2, u3, u4, u5])
        db.flush()

        # ── Categories (Tenant 1) ─────────────────────────────────────────────
        cat_electronics = Category(tenant_id=t1.id, parent_id=None, name="Electronics",    slug="electronics",       sort_order=1)
        cat_accessories = Category(tenant_id=t1.id, parent_id=None, name="Accessories",    slug="accessories",       sort_order=2)
        cat_refurb      = Category(tenant_id=t1.id, parent_id=None, name="Refurbished",    slug="refurbished",       sort_order=3)
        db.add_all([cat_electronics, cat_accessories, cat_refurb])
        db.flush()

        cat_laptops  = Category(tenant_id=t1.id, parent_id=cat_electronics.id, name="Laptops",          slug="electronics-laptops",     sort_order=1)
        cat_phones   = Category(tenant_id=t1.id, parent_id=cat_electronics.id, name="Smartphones",      slug="electronics-smartphones", sort_order=2)
        cat_audio    = Category(tenant_id=t1.id, parent_id=cat_electronics.id, name="Audio",            slug="electronics-audio",       sort_order=3)
        cat_cables   = Category(tenant_id=t1.id, parent_id=cat_accessories.id, name="Cables & Chargers",slug="accessories-cables",      sort_order=1)
        cat_cases    = Category(tenant_id=t1.id, parent_id=cat_accessories.id, name="Protective Cases", slug="accessories-cases",       sort_order=2)

        cat_mens     = Category(tenant_id=t2.id, parent_id=None, name="Mens Clothing",   slug="mens",   sort_order=1)
        cat_womens   = Category(tenant_id=t2.id, parent_id=None, name="Womens Clothing", slug="womens", sort_order=2)
        db.add_all([cat_laptops, cat_phones, cat_audio, cat_cables, cat_cases, cat_mens, cat_womens])
        db.flush()

        # ── Tags ──────────────────────────────────────────────────────────────
        tag_best    = Tag(tenant_id=t1.id, name="bestseller",  color_hex="#FF6B35")
        tag_new     = Tag(tenant_id=t1.id, name="new-arrival", color_hex="#4ECDC4")
        tag_sale    = Tag(tenant_id=t1.id, name="sale",        color_hex="#FF3366")
        tag_bundle  = Tag(tenant_id=t1.id, name="bundle",      color_hex="#A855F7")
        tag2_new    = Tag(tenant_id=t2.id, name="new-season",  color_hex="#10B981")
        tag2_sust   = Tag(tenant_id=t2.id, name="sustainable", color_hex="#22C55E")
        db.add_all([tag_best, tag_new, tag_sale, tag_bundle, tag2_new, tag2_sust])
        db.flush()

        # ── Products ──────────────────────────────────────────────────────────
        p1 = Product(tenant_id=t1.id, category_id=cat_laptops.id, sku="LAPTOP-PRO-15",
                     name="ProBook 15 Laptop", slug="probook-15-laptop",
                     description="Ultra-thin 15\" laptop with Intel Core i7, 16GB RAM, 512GB SSD.",
                     price=Decimal("1299.99"), compare_at_price=Decimal("1499.99"), cost_price=Decimal("780.00"),
                     stock_quantity=45, weight_grams=1850, status="active")
        p2 = Product(tenant_id=t1.id, category_id=cat_phones.id,  sku="PHONE-X1-128",
                     name="FlexPhone X1 (128GB)", slug="flexphone-x1-128gb",
                     description="Flagship smartphone with 6.7\" AMOLED, triple camera, 5G.",
                     price=Decimal("899.99"), compare_at_price=Decimal("999.99"), cost_price=Decimal("520.00"),
                     stock_quantity=200, weight_grams=195, status="active")
        p3 = Product(tenant_id=t1.id, category_id=cat_audio.id,   sku="HDPH-NOISE-BT",
                     name="SoundCloud NC Headphones", slug="soundcloud-nc-headphones",
                     description="Over-ear wireless headphones with 40hr battery and ANC.",
                     price=Decimal("249.99"), compare_at_price=Decimal("299.99"), cost_price=Decimal("110.00"),
                     stock_quantity=300, weight_grams=290, status="active")
        p4 = Product(tenant_id=t1.id, category_id=cat_cables.id,  sku="CABLE-USBC-2M",
                     name="USB-C to USB-C Cable 2m", slug="usbc-cable-2m",
                     description="100W fast-charging, 40Gbps data USB-C cable.",
                     price=Decimal("19.99"), cost_price=Decimal("4.50"),
                     stock_quantity=1200, weight_grams=85, status="active")
        p5 = Product(tenant_id=t2.id, category_id=cat_mens.id,    sku="MENS-TEE-BLK-M",
                     name="Classic Black Tee (M)", slug="classic-black-tee-m",
                     description="100% organic cotton classic fit crew neck.",
                     price=Decimal("29.99"), cost_price=Decimal("8.00"),
                     stock_quantity=150, weight_grams=200, status="active")
        p6 = Product(tenant_id=t2.id, category_id=cat_womens.id,  sku="WMNS-DRESS-FLR",
                     name="Floral Wrap Dress", slug="floral-wrap-dress",
                     description="Lightweight floral print wrap dress for summer.",
                     price=Decimal("79.99"), compare_at_price=Decimal("99.99"), cost_price=Decimal("22.00"),
                     stock_quantity=60, weight_grams=350, status="active")
        db.add_all([p1, p2, p3, p4, p5, p6])
        db.flush()

        # Product tags
        db.add_all([
            ProductTag(product_id=p1.id, tag_id=tag_best.id),
            ProductTag(product_id=p1.id, tag_id=tag_new.id),
            ProductTag(product_id=p2.id, tag_id=tag_best.id),
            ProductTag(product_id=p2.id, tag_id=tag_sale.id),
            ProductTag(product_id=p3.id, tag_id=tag_sale.id),
            ProductTag(product_id=p5.id, tag_id=tag2_new.id),
            ProductTag(product_id=p5.id, tag_id=tag2_sust.id),
            ProductTag(product_id=p6.id, tag_id=tag2_new.id),
        ])
        db.flush()

        # ── Orders ────────────────────────────────────────────────────────────
        o1 = Order(
            tenant_id=t1.id, user_id=u3.id, order_number="ORD-2024-00001", status="delivered",
            subtotal=Decimal("1299.99"), tax_amount=Decimal("117.00"), total_amount=Decimal("1416.99"),
            currency="USD", shipping_name="Diana Lee", shipping_address_line1="123 Main St",
            shipping_city="Austin", shipping_state="TX", shipping_postal_code="78701", shipping_country="US",
        )
        o2 = Order(
            tenant_id=t1.id, user_id=u3.id, order_number="ORD-2024-00002", status="shipped",
            subtotal=Decimal("899.99"), discount_amount=Decimal("50.00"), tax_amount=Decimal("81.00"),
            total_amount=Decimal("930.99"), currency="USD",
            shipping_name="Diana Lee", shipping_address_line1="123 Main St",
            shipping_city="Austin", shipping_state="TX", shipping_postal_code="78701", shipping_country="US",
        )
        o3 = Order(
            tenant_id=t2.id, user_id=u5.id, order_number="ORD-2024-00101", status="confirmed",
            subtotal=Decimal("109.98"), tax_amount=Decimal("9.90"), shipping_cost=Decimal("5.99"),
            total_amount=Decimal("125.87"), currency="USD",
            shipping_name="Priya Nair", shipping_address_line1="22 Fashion Ave",
            shipping_city="New York", shipping_state="NY", shipping_postal_code="10001", shipping_country="US",
        )
        db.add_all([o1, o2, o3])
        db.flush()

        # Order items
        db.add_all([
            OrderItem(order_id=o1.id, product_id=p1.id, product_name=p1.name, product_sku=p1.sku,
                      unit_price=Decimal("1299.99"), quantity=1, line_total=Decimal("1299.99")),
            OrderItem(order_id=o2.id, product_id=p2.id, product_name=p2.name, product_sku=p2.sku,
                      unit_price=Decimal("899.99"), quantity=1, discount_percent=Decimal("5.56"),
                      line_total=Decimal("849.99")),
            OrderItem(order_id=o3.id, product_id=p5.id, product_name=p5.name, product_sku=p5.sku,
                      unit_price=Decimal("29.99"), quantity=1, line_total=Decimal("29.99")),
            OrderItem(order_id=o3.id, product_id=p6.id, product_name=p6.name, product_sku=p6.sku,
                      unit_price=Decimal("79.99"), quantity=1, line_total=Decimal("79.99")),
        ])
        db.flush()

        # Payments
        db.add_all([
            Payment(order_id=o1.id, provider="stripe", provider_transaction_id="ch_3OhXKUA1",
                    amount=Decimal("1416.99"), status="captured", payment_method="card", card_last4="4242",
                    paid_at=datetime(2024, 3, 1, 14, 23)),
            Payment(order_id=o2.id, provider="paypal", provider_transaction_id="PAYPAL-TXN-001",
                    amount=Decimal("930.99"), status="captured", payment_method="wallet",
                    paid_at=datetime(2024, 4, 1, 17, 46)),
            Payment(order_id=o3.id, provider="stripe", provider_transaction_id="ch_3OhXKUBZ",
                    amount=Decimal("125.87"), status="captured", payment_method="card", card_last4="5678",
                    paid_at=datetime(2024, 4, 3, 16, 31)),
        ])
        db.flush()

        # Shipments
        db.add_all([
            Shipment(order_id=o1.id, carrier="FedEx", tracking_number="794644823741",
                     status="delivered", weight_grams=1850,
                     shipped_at=datetime(2024, 3, 2, 8, 0), delivered_at=datetime(2024, 3, 4, 14, 30)),
            Shipment(order_id=o2.id, carrier="DHL", tracking_number="1234567890",
                     status="in_transit", weight_grams=195,
                     shipped_at=datetime(2024, 4, 2, 7, 30)),
        ])
        db.flush()

        # Analytics: Events
        db.add_all([
            Event(tenant_id=t1.id, user_id=u3.id, session_id="sess_abc123",
                  event_type="product_view", entity_type="product", entity_id=p1.id,
                  ip_address="192.168.1.10", page_url="/products/probook-15-laptop",
                  occurred_at=datetime(2024, 3, 1, 14, 12)),
            Event(tenant_id=t1.id, user_id=u3.id, session_id="sess_abc123",
                  event_type="add_to_cart", entity_type="product", entity_id=p1.id,
                  ip_address="192.168.1.10", occurred_at=datetime(2024, 3, 1, 14, 15)),
            Event(tenant_id=t1.id, user_id=u3.id, session_id="sess_abc123",
                  event_type="purchase", entity_type="order", entity_id=o1.id,
                  ip_address="192.168.1.10", occurred_at=datetime(2024, 3, 1, 14, 22)),
            Event(tenant_id=t1.id, user_id=None,  session_id="sess_anon1",
                  event_type="page_view", ip_address="8.8.8.8",
                  referrer_url="https://google.com", page_url="/",
                  occurred_at=datetime(2024, 4, 5, 11, 0)),
        ])
        db.flush()

        # Analytics: Session logs
        db.add_all([
            SessionLog(tenant_id=t1.id, user_id=u3.id, session_id="sess_abc123",
                       started_at=datetime(2024, 3, 1, 14, 10), ended_at=datetime(2024, 3, 1, 14, 24),
                       duration_seconds=840, page_views=4, device_type="desktop", country_code="US",
                       utm_source="google", utm_medium="organic"),
            SessionLog(tenant_id=t1.id, user_id=None, session_id="sess_anon1",
                       started_at=datetime(2024, 4, 5, 11, 0), ended_at=datetime(2024, 4, 5, 11, 8),
                       duration_seconds=480, page_views=3, device_type="desktop", country_code="US",
                       utm_source="bing", utm_medium="cpc", utm_campaign="electronics-q2"),
        ])
        db.flush()

        # Analytics: Metrics
        db.add_all([
            Metric(tenant_id=t1.id, metric_date=date(2024, 3, 1),  metric_name="revenue",       metric_value=Decimal("1416.99")),
            Metric(tenant_id=t1.id, metric_date=date(2024, 3, 1),  metric_name="orders_count",  metric_value=Decimal("1")),
            Metric(tenant_id=t1.id, metric_date=date(2024, 4, 1),  metric_name="revenue",       metric_value=Decimal("930.99")),
            Metric(tenant_id=t1.id, metric_date=date(2024, 4, 1),  metric_name="orders_count",  metric_value=Decimal("1")),
            Metric(tenant_id=t1.id, metric_date=date(2024, 4, 1),  metric_name="page_views",    metric_value=Decimal("5")),
            Metric(tenant_id=t1.id, metric_date=date(2024, 4, 3),  metric_name="conversion_rate", metric_value=Decimal("0.3333")),
        ])

        db.commit()
        print(f"✅  Seeded: {db.query(Tenant).count()} tenants, {db.query(User).count()} users, "
              f"{db.query(Product).count()} products, {db.query(Order).count()} orders.")

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    seed()
