-- =============================================================================
-- ShopForge SaaS — Full Database DDL Schema
-- Compatible with: PostgreSQL 14+ / SQLite 3.35+
-- Generated: 2024-01-10
-- =============================================================================

-- =============================================================================
-- IDENTITY LAYER
-- =============================================================================

CREATE TABLE tenants (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(255)    NOT NULL,
    slug            VARCHAR(100)    NOT NULL UNIQUE,
    plan            VARCHAR(50)     NOT NULL DEFAULT 'free'
                        CHECK (plan IN ('free', 'starter', 'pro', 'enterprise')),
    is_active       BOOLEAN         NOT NULL DEFAULT TRUE,
    max_products    INTEGER         NOT NULL DEFAULT 100,
    created_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_tenants_slug ON tenants (slug);
COMMENT ON TABLE tenants IS 'Root SaaS tenant record. Every other entity is scoped by tenant_id.';
COMMENT ON COLUMN tenants.slug IS 'URL-safe unique identifier used for subdomain routing e.g. acme.shopforge.io';
COMMENT ON COLUMN tenants.plan IS 'Subscription tier controlling feature access and limits';


CREATE TABLE roles (
    id              SERIAL PRIMARY KEY,
    tenant_id       INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    name            VARCHAR(100)    NOT NULL,
    description     TEXT,
    is_system       BOOLEAN         NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_roles_tenant_name UNIQUE (tenant_id, name)
);
CREATE INDEX ix_roles_tenant_id ON roles (tenant_id);
COMMENT ON TABLE roles IS 'User roles scoped per tenant for RBAC (Role-Based Access Control)';
COMMENT ON COLUMN roles.is_system IS 'System roles are auto-created (owner, admin, staff, customer) and cannot be deleted';


CREATE TABLE permissions (
    id              SERIAL PRIMARY KEY,
    code            VARCHAR(100)    NOT NULL UNIQUE,
    description     TEXT,
    resource        VARCHAR(50)     NOT NULL,
    action          VARCHAR(20)     NOT NULL
                        CHECK (action IN ('create', 'read', 'update', 'delete', 'export'))
);
COMMENT ON TABLE permissions IS 'Granular permission codes assigned to roles';
COMMENT ON COLUMN permissions.code IS 'Namespaced permission code e.g. products:write, orders:refund';
COMMENT ON COLUMN permissions.resource IS 'Resource group: products | orders | users | reports | settings | analytics';


CREATE TABLE role_permissions (
    role_id         INTEGER         NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    permission_id   INTEGER         NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);
COMMENT ON TABLE role_permissions IS 'Many-to-many join table linking roles to their granted permissions';


CREATE TABLE users (
    id              SERIAL PRIMARY KEY,
    tenant_id       INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    role_id         INTEGER                  REFERENCES roles(id) ON DELETE SET NULL,
    email           VARCHAR(255)    NOT NULL,
    username        VARCHAR(100)    NOT NULL,
    hashed_password VARCHAR(255)    NOT NULL,
    first_name      VARCHAR(100),
    last_name       VARCHAR(100),
    phone           VARCHAR(20),
    avatar_url      TEXT,
    is_active       BOOLEAN         NOT NULL DEFAULT TRUE,
    is_verified     BOOLEAN         NOT NULL DEFAULT FALSE,
    last_login_at   TIMESTAMP,
    created_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_users_tenant_email    UNIQUE (tenant_id, email),
    CONSTRAINT uq_users_tenant_username UNIQUE (tenant_id, username)
);
CREATE INDEX ix_users_tenant_id ON users (tenant_id);
CREATE INDEX ix_users_email ON users (email);
COMMENT ON TABLE users IS 'Platform users — both store admins/staff and end-customers, scoped per tenant';
COMMENT ON COLUMN users.hashed_password IS 'Bcrypt-hashed password — never store plaintext';
COMMENT ON COLUMN users.is_verified IS 'Set to TRUE after email verification link is clicked';


-- =============================================================================
-- CATALOG LAYER
-- =============================================================================

CREATE TABLE categories (
    id              SERIAL PRIMARY KEY,
    tenant_id       INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    parent_id       INTEGER                  REFERENCES categories(id) ON DELETE SET NULL,
    name            VARCHAR(200)    NOT NULL,
    slug            VARCHAR(200)    NOT NULL,
    description     TEXT,
    image_url       TEXT,
    sort_order      INTEGER         NOT NULL DEFAULT 0,
    is_visible      BOOLEAN         NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_categories_tenant_slug UNIQUE (tenant_id, slug)
);
CREATE INDEX ix_categories_tenant_id ON categories (tenant_id);
CREATE INDEX ix_categories_parent_id ON categories (parent_id);
COMMENT ON TABLE categories IS 'Hierarchical product category tree using adjacency list pattern';
COMMENT ON COLUMN categories.parent_id IS 'NULL = root-level category; non-NULL = subcategory pointing to its parent';
COMMENT ON COLUMN categories.sort_order IS 'Display ordering within the same parent level (ASC)';


CREATE TABLE tags (
    id              SERIAL PRIMARY KEY,
    tenant_id       INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    name            VARCHAR(100)    NOT NULL,
    color_hex       VARCHAR(7),
    CONSTRAINT uq_tags_tenant_name UNIQUE (tenant_id, name)
);
COMMENT ON TABLE tags IS 'Flexible product labels for search filtering and marketing segmentation';
COMMENT ON COLUMN tags.color_hex IS 'Hex color for UI badge display e.g. #FF5733';


CREATE TABLE products (
    id                  SERIAL PRIMARY KEY,
    tenant_id           INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    category_id         INTEGER                  REFERENCES categories(id) ON DELETE SET NULL,
    sku                 VARCHAR(100)    NOT NULL,
    name                VARCHAR(500)    NOT NULL,
    slug                VARCHAR(500)    NOT NULL,
    description         TEXT,
    price               NUMERIC(12,2)   NOT NULL CHECK (price >= 0),
    compare_at_price    NUMERIC(12,2),
    cost_price          NUMERIC(12,2),
    stock_quantity      INTEGER         NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    weight_grams        INTEGER,
    status              VARCHAR(20)     NOT NULL DEFAULT 'draft'
                            CHECK (status IN ('draft', 'active', 'archived')),
    is_digital          BOOLEAN         NOT NULL DEFAULT FALSE,
    requires_shipping   BOOLEAN         NOT NULL DEFAULT TRUE,
    meta_title          VARCHAR(255),
    meta_description    TEXT,
    created_at          TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_products_tenant_sku UNIQUE (tenant_id, sku)
);
CREATE INDEX ix_products_tenant_id ON products (tenant_id);
CREATE INDEX ix_products_category_id ON products (category_id);
CREATE INDEX ix_products_status ON products (status);
COMMENT ON TABLE products IS 'Core product entity — supports physical and digital products';
COMMENT ON COLUMN products.sku IS 'Stock Keeping Unit — unique product code per tenant';
COMMENT ON COLUMN products.compare_at_price IS 'Original price shown as strikethrough on sale items';
COMMENT ON COLUMN products.cost_price IS 'Internal procurement cost used for profit margin reporting (visible to admins only)';
COMMENT ON COLUMN products.status IS 'Lifecycle: draft (invisible) → active (live in store) → archived (hidden, kept for history)';


CREATE TABLE product_tags (
    product_id  INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    tag_id      INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (product_id, tag_id)
);
COMMENT ON TABLE product_tags IS 'Many-to-many join table: products ↔ tags';


-- =============================================================================
-- COMMERCE LAYER
-- =============================================================================

CREATE TABLE orders (
    id                      SERIAL PRIMARY KEY,
    tenant_id               INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    user_id                 INTEGER                  REFERENCES users(id) ON DELETE SET NULL,
    order_number            VARCHAR(50)     NOT NULL UNIQUE,
    status                  VARCHAR(30)     NOT NULL DEFAULT 'pending'
                                CHECK (status IN ('pending','confirmed','processing','shipped','delivered','cancelled','refunded')),
    subtotal                NUMERIC(12,2)   NOT NULL,
    discount_amount         NUMERIC(12,2)   NOT NULL DEFAULT 0.00,
    tax_amount              NUMERIC(12,2)   NOT NULL DEFAULT 0.00,
    shipping_cost           NUMERIC(12,2)   NOT NULL DEFAULT 0.00,
    total_amount            NUMERIC(12,2)   NOT NULL CHECK (total_amount >= 0),
    currency                VARCHAR(3)      NOT NULL DEFAULT 'USD',
    -- Immutable shipping address snapshot
    shipping_name           VARCHAR(255),
    shipping_address_line1  VARCHAR(255),
    shipping_address_line2  VARCHAR(255),
    shipping_city           VARCHAR(100),
    shipping_state          VARCHAR(100),
    shipping_postal_code    VARCHAR(20),
    shipping_country        VARCHAR(2),
    customer_notes          TEXT,
    internal_notes          TEXT,
    placed_at               TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_orders_tenant_id ON orders (tenant_id);
CREATE INDEX ix_orders_user_id ON orders (user_id);
CREATE INDEX ix_orders_status ON orders (status);
CREATE INDEX ix_orders_placed_at ON orders (placed_at);
COMMENT ON TABLE orders IS 'Customer purchase orders. user_id is NULL for guest checkout.';
COMMENT ON COLUMN orders.order_number IS 'Human-readable reference shown to customers e.g. ORD-2024-00001';
COMMENT ON COLUMN orders.shipping_country IS 'ISO 3166-1 alpha-2 two-letter country code';
COMMENT ON COLUMN orders.internal_notes IS 'Admin-only notes — never shown to the customer';


CREATE TABLE order_items (
    id              SERIAL PRIMARY KEY,
    order_id        INTEGER         NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id      INTEGER                  REFERENCES products(id) ON DELETE SET NULL,
    -- Immutable product snapshot at time of order
    product_name    VARCHAR(500)    NOT NULL,
    product_sku     VARCHAR(100)    NOT NULL,
    unit_price      NUMERIC(12,2)   NOT NULL CHECK (unit_price >= 0),
    quantity        INTEGER         NOT NULL CHECK (quantity > 0),
    discount_percent NUMERIC(5,2)   NOT NULL DEFAULT 0.00
                        CHECK (discount_percent BETWEEN 0 AND 100),
    line_total      NUMERIC(12,2)   NOT NULL
);
CREATE INDEX ix_order_items_order_id ON order_items (order_id);
CREATE INDEX ix_order_items_product_id ON order_items (product_id);
COMMENT ON TABLE order_items IS 'Line items within an order. Product data is snapshotted to prevent price drift.';
COMMENT ON COLUMN order_items.product_id IS 'References products but is nullable — product may be deleted post-order';


CREATE TABLE payments (
    id                      SERIAL PRIMARY KEY,
    order_id                INTEGER         NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    provider                VARCHAR(50)     NOT NULL,
    provider_transaction_id VARCHAR(255),
    amount                  NUMERIC(12,2)   NOT NULL,
    currency                VARCHAR(3)      NOT NULL DEFAULT 'USD',
    status                  VARCHAR(20)     NOT NULL DEFAULT 'pending'
                                CHECK (status IN ('pending','authorized','captured','failed','refunded')),
    payment_method          VARCHAR(50),
    card_last4              VARCHAR(4),
    failure_reason          TEXT,
    paid_at                 TIMESTAMP,
    created_at              TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_payments_order_id ON payments (order_id);
CREATE INDEX ix_payments_status ON payments (status);
COMMENT ON TABLE payments IS 'Payment transaction attempts for an order. Multiple rows possible per order.';
COMMENT ON COLUMN payments.provider IS 'Payment gateway identifier: stripe | paypal | square | manual';
COMMENT ON COLUMN payments.card_last4 IS 'Last 4 digits only — full card numbers must never be stored';


CREATE TABLE shipments (
    id                      SERIAL PRIMARY KEY,
    order_id                INTEGER         NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    carrier                 VARCHAR(100),
    tracking_number         VARCHAR(255),
    tracking_url            TEXT,
    status                  VARCHAR(30)     NOT NULL DEFAULT 'pending'
                                CHECK (status IN ('pending','packed','in_transit','out_for_delivery','delivered','failed')),
    weight_grams            INTEGER,
    estimated_delivery_date DATE,
    shipped_at              TIMESTAMP,
    delivered_at            TIMESTAMP,
    created_at              TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_shipments_order_id ON shipments (order_id);
CREATE INDEX ix_shipments_tracking_number ON shipments (tracking_number);
COMMENT ON TABLE shipments IS 'Fulfilment records. An order may have multiple shipments for partial fulfilment.';


-- =============================================================================
-- ANALYTICS LAYER
-- =============================================================================

CREATE TABLE events (
    id              BIGSERIAL PRIMARY KEY,
    tenant_id       INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    user_id         INTEGER                  REFERENCES users(id) ON DELETE SET NULL,
    session_id      VARCHAR(128),
    event_type      VARCHAR(100)    NOT NULL,
    entity_type     VARCHAR(50),
    entity_id       INTEGER,
    properties      TEXT,
    ip_address      VARCHAR(45),
    user_agent      TEXT,
    referrer_url    TEXT,
    page_url        TEXT,
    occurred_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_events_tenant_id ON events (tenant_id);
CREATE INDEX ix_events_user_id ON events (user_id);
CREATE INDEX ix_events_session_id ON events (session_id);
CREATE INDEX ix_events_event_type ON events (event_type);
CREATE INDEX ix_events_occurred_at ON events (occurred_at);
COMMENT ON TABLE events IS 'Append-only behavioral event stream. Write-heavy; never update existing rows.';
COMMENT ON COLUMN events.event_type IS 'Event name: page_view | product_view | add_to_cart | purchase | search | click';
COMMENT ON COLUMN events.entity_type IS 'The entity this event relates to: product | order | category | page';
COMMENT ON COLUMN events.properties IS 'JSON blob of arbitrary additional event properties';


CREATE TABLE session_logs (
    id              SERIAL PRIMARY KEY,
    tenant_id       INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    user_id         INTEGER                  REFERENCES users(id) ON DELETE SET NULL,
    session_id      VARCHAR(128)    NOT NULL UNIQUE,
    started_at      TIMESTAMP       NOT NULL,
    ended_at        TIMESTAMP,
    duration_seconds INTEGER,
    page_views      INTEGER         NOT NULL DEFAULT 0,
    device_type     VARCHAR(20),
    country_code    VARCHAR(2),
    utm_source      VARCHAR(200),
    utm_medium      VARCHAR(200),
    utm_campaign    VARCHAR(200)
);
CREATE INDEX ix_session_logs_tenant_id ON session_logs (tenant_id);
CREATE INDEX ix_session_logs_started_at ON session_logs (started_at);
COMMENT ON TABLE session_logs IS 'Aggregated session summary. One row per unique browser session derived from raw events.';
COMMENT ON COLUMN session_logs.utm_source IS 'Marketing attribution: UTM source parameter e.g. google, newsletter, instagram';


CREATE TABLE metrics (
    id              SERIAL PRIMARY KEY,
    tenant_id       INTEGER         NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    metric_date     DATE            NOT NULL,
    metric_name     VARCHAR(100)    NOT NULL,
    metric_value    NUMERIC(20,4)   NOT NULL,
    dimension_key   VARCHAR(100),
    CONSTRAINT uq_metrics_tenant_date_name_dim
        UNIQUE (tenant_id, metric_date, metric_name, dimension_key)
);
CREATE INDEX ix_metrics_tenant_date ON metrics (tenant_id, metric_date);
COMMENT ON TABLE metrics IS 'Pre-aggregated daily KPI metrics per tenant for dashboard reporting';
COMMENT ON COLUMN metrics.metric_name IS 'KPI: revenue | orders_count | avg_order_value | new_users | conversion_rate | cart_abandonment_rate';
COMMENT ON COLUMN metrics.dimension_key IS 'Optional breakdown dimension e.g. country:US, source:google, device:mobile';
