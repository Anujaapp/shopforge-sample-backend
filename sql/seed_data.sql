-- =============================================================================
-- ShopForge SaaS — Seed Data
-- Run AFTER schema.sql — populates each table with realistic sample data
-- =============================================================================

-- -----------------------------------------------------------------------
-- TENANTS
-- -----------------------------------------------------------------------
INSERT INTO tenants (name, slug, plan, is_active, max_products) VALUES
    ('Acme Electronics',    'acme-electronics',  'pro',        TRUE,  500),
    ('Urban Threads Co.',   'urban-threads',      'starter',   TRUE,  200),
    ('Green Leaf Organics', 'green-leaf',         'enterprise',TRUE, 5000),
    ('Demo Store',          'demo',               'free',      TRUE,  100);

-- -----------------------------------------------------------------------
-- ROLES  (system roles per tenant)
-- -----------------------------------------------------------------------
-- Tenant 1 roles
INSERT INTO roles (tenant_id, name, description, is_system) VALUES
    (1, 'owner',    'Full access — tenant owner', TRUE),
    (1, 'admin',    'Store admin — manage products and orders', TRUE),
    (1, 'staff',    'Warehouse staff — view and fulfill orders', TRUE),
    (1, 'customer', 'Regular customer — shop only', TRUE);

-- Tenant 2 roles
INSERT INTO roles (tenant_id, name, description, is_system) VALUES
    (2, 'owner',    'Full access', TRUE),
    (2, 'staff',    'Staff role', TRUE),
    (2, 'customer', 'Customer role', TRUE);

-- -----------------------------------------------------------------------
-- PERMISSIONS
-- -----------------------------------------------------------------------
INSERT INTO permissions (code, description, resource, action) VALUES
    ('products:create',  'Create new products',            'products',  'create'),
    ('products:read',    'View product catalog',           'products',  'read'),
    ('products:update',  'Edit existing products',         'products',  'update'),
    ('products:delete',  'Delete products',                'products',  'delete'),
    ('orders:read',      'View orders',                    'orders',    'read'),
    ('orders:update',    'Update order status',            'orders',    'update'),
    ('orders:refund',    'Issue refunds',                  'orders',    'delete'),
    ('users:read',       'View user list',                 'users',     'read'),
    ('users:update',     'Edit users',                     'users',     'update'),
    ('reports:read',     'View analytics reports',         'reports',   'read'),
    ('reports:export',   'Export report data',             'reports',   'export'),
    ('settings:update',  'Change store settings',         'settings',   'update');

-- Role → Permission assignments (Tenant 1)
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r, permissions p
WHERE r.tenant_id = 1 AND r.name = 'owner';  -- owner gets all

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r, permissions p
WHERE r.tenant_id = 1 AND r.name = 'admin'
  AND p.code IN ('products:create','products:read','products:update','orders:read','orders:update','reports:read');

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r, permissions p
WHERE r.tenant_id = 1 AND r.name = 'staff'
  AND p.code IN ('orders:read','orders:update','products:read');

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id FROM roles r, permissions p
WHERE r.tenant_id = 1 AND r.name = 'customer'
  AND p.code IN ('products:read','orders:read');

-- -----------------------------------------------------------------------
-- USERS
-- -----------------------------------------------------------------------
INSERT INTO users (tenant_id, role_id, email, username, hashed_password, first_name, last_name, phone, is_active, is_verified) VALUES
    -- Tenant 1
    (1, 1, 'alice@acme.com',       'alice',    '$2b$12$XaHashedPasswordExample1', 'Alice',   'Johnson', '+1-555-0101', TRUE,  TRUE),
    (1, 2, 'bob@acme.com',         'bob.mgr',  '$2b$12$XaHashedPasswordExample2', 'Bob',     'Martinez', '+1-555-0102', TRUE, TRUE),
    (1, 3, 'charlie@acme.com',     'charlie',  '$2b$12$XaHashedPasswordExample3', 'Charlie', 'Brown',   '+1-555-0103', TRUE,  TRUE),
    (1, 4, 'diana@example.com',    'diana_c',  '$2b$12$XaHashedPasswordExample4', 'Diana',   'Lee',     NULL,          TRUE,  TRUE),
    (1, 4, 'ethan@example.com',    'ethan_x',  '$2b$12$XaHashedPasswordExample5', 'Ethan',   'Smith',   NULL,          TRUE,  FALSE),
    -- Tenant 2
    (2, 5, 'founder@threads.co',   'founder',  '$2b$12$XaHashedPasswordExample6', 'Sara',    'Chen',    '+1-555-0201', TRUE,  TRUE),
    (2, 6, 'ops@threads.co',       'ops_team', '$2b$12$XaHashedPasswordExample7', 'Mike',    'Pool',    '+1-555-0202', TRUE,  TRUE),
    (2, 7, 'customer1@gmail.com',  'fashfan1', '$2b$12$XaHashedPasswordExample8', 'Priya',   'Nair',    NULL,          TRUE,  TRUE);

-- -----------------------------------------------------------------------
-- CATEGORIES  (Tenant 1 — hierarchical)
-- -----------------------------------------------------------------------
INSERT INTO categories (tenant_id, parent_id, name, slug, description, sort_order, is_visible) VALUES
    -- Root categories
    (1, NULL, 'Electronics',          'electronics',         'All electronic products',           1, TRUE),
    (1, NULL, 'Accessories',          'accessories',         'Cables, cases, and add-ons',        2, TRUE),
    (1, NULL, 'Refurbished',          'refurbished',         'Certified refurbished products',    3, TRUE);

-- Subcategories (parent_id set to the root category ids above)
INSERT INTO categories (tenant_id, parent_id, name, slug, description, sort_order, is_visible) VALUES
    (1, 1, 'Laptops',           'electronics-laptops',       'Laptops and notebooks',             1, TRUE),
    (1, 1, 'Smartphones',       'electronics-smartphones',   'Mobile phones and accessories',     2, TRUE),
    (1, 1, 'Audio',             'electronics-audio',         'Headphones, speakers, earbuds',     3, TRUE),
    (1, 2, 'Cables & Chargers', 'accessories-cables',        'USB, HDMI, and power cables',       1, TRUE),
    (1, 2, 'Protective Cases',  'accessories-cases',         'Phone and laptop protection',       2, TRUE);

-- Tenant 2 categories
INSERT INTO categories (tenant_id, parent_id, name, slug, description, sort_order, is_visible) VALUES
    (2, NULL, 'Mens Clothing',    'mens',     'Men''s fashion collection', 1, TRUE),
    (2, NULL, 'Womens Clothing',  'womens',   'Women''s fashion collection', 2, TRUE),
    (2, NULL, 'Accessories',      'acc',      'Bags, hats, and belts', 3, TRUE);

-- -----------------------------------------------------------------------
-- TAGS
-- -----------------------------------------------------------------------
INSERT INTO tags (tenant_id, name, color_hex) VALUES
    (1, 'bestseller',   '#FF6B35'),
    (1, 'new-arrival',  '#4ECDC4'),
    (1, 'sale',         '#FF3366'),
    (1, 'bundle',       '#A855F7'),
    (1, 'fragile',      '#EAB308'),
    (2, 'new-season',   '#10B981'),
    (2, 'limited-ed',   '#F59E0B'),
    (2, 'sustainable',  '#22C55E');

-- -----------------------------------------------------------------------
-- PRODUCTS  (Tenant 1)
-- -----------------------------------------------------------------------
INSERT INTO products (tenant_id, category_id, sku, name, slug, description, price, compare_at_price, cost_price, stock_quantity, weight_grams, status, is_digital, requires_shipping) VALUES
    (1, 4, 'LAPTOP-PRO-15',   'ProBook 15 Laptop',        'probook-15-laptop',
      'Ultra-thin 15" laptop with Intel Core i7, 16GB RAM, 512GB SSD, and 4K OLED display.',
      1299.99, 1499.99, 780.00, 45, 1850, 'active', FALSE, TRUE),

    (1, 4, 'LAPTOP-BUDGET-13', 'StudyMate 13 Laptop',     'studymate-13-laptop',
      'Affordable 13" laptop perfect for students. 8GB RAM, 256GB SSD.',
      549.99, NULL, 310.00, 120, 1400, 'active', FALSE, TRUE),

    (1, 5, 'PHONE-X1-128',    'FlexPhone X1 (128GB)',     'flexphone-x1-128gb',
      'Flagship smartphone with 6.7" AMOLED display, triple camera, 5G.',
      899.99, 999.99, 520.00, 200, 195, 'active', FALSE, TRUE),

    (1, 5, 'PHONE-X1-256',    'FlexPhone X1 (256GB)',     'flexphone-x1-256gb',
      'FlexPhone X1 with 256GB internal storage.',
      999.99, NULL, 580.00, 85, 195, 'active', FALSE, TRUE),

    (1, 6, 'HDPH-NOISE-BT',   'SoundCloud Noise Cancelling Headphones', 'soundcloud-nc-headphones',
      'Over-ear wireless headphones with 40hr battery and active noise cancellation.',
      249.99, 299.99, 110.00, 300, 290, 'active', FALSE, TRUE),

    (1, 6, 'EARBUDS-PRO',     'AirBud Pro Earbuds',       'airbud-pro-earbuds',
      'True wireless earbuds with spatial audio and 6hr battery.',
      179.99, NULL, 65.00, 500, 55, 'active', FALSE, TRUE),

    (1, 7, 'CABLE-USBC-2M',   'USB-C to USB-C Cable 2m',  'usbc-cable-2m',
      '100W fast-charging, 40Gbps data transfer USB-C cable.',
      19.99, NULL, 4.50, 1200, 85, 'active', FALSE, TRUE),

    (1, 8, 'CASE-X1-CLEAR',   'FlexPhone X1 Clear Case',  'flexphone-x1-clear-case',
      'Military-grade drop protection with crystal clear back.',
      24.99, 34.99, 5.00, 800, 40, 'active', FALSE, TRUE),

    (1, 3, 'REFURB-PHONE-A',  'Certified Refurb FlexPhone X (Grade A)', 'refurb-flexphone-x',
      'Grade A refurbished smartphone. 12-month warranty included.',
      399.99, 899.99, 200.00, 30, 195, 'active', FALSE, TRUE),

    (1, 4, 'LAPTOP-DRAFT-V2', 'NextGen UltraBook (Coming Soon)', 'nextgen-ultrabook',
      'Next generation ultrabook — coming Q2 2024.',
      0.00, NULL, NULL, 0, NULL, 'draft', FALSE, TRUE);

-- Tenant 2 products
INSERT INTO products (tenant_id, category_id, sku, name, slug, description, price, compare_at_price, cost_price, stock_quantity, weight_grams, status, is_digital, requires_shipping) VALUES
    (2, 9,  'MENS-TEE-BLK-M',  'Classic Black Tee (M)',    'classic-black-tee-m',
      '100% organic cotton classic fit crew neck t-shirt in black.',
      29.99, NULL, 8.00, 150, 200, 'active', FALSE, TRUE),

    (2, 10, 'WMNS-DRESS-FLR',  'Floral Wrap Dress',         'floral-wrap-dress',
      'Lightweight floral print wrap dress — perfect for summer.',
      79.99, 99.99, 22.00, 60, 350, 'active', FALSE, TRUE);

-- -----------------------------------------------------------------------
-- PRODUCT TAGS
-- -----------------------------------------------------------------------
INSERT INTO product_tags (product_id, tag_id) VALUES
    (1, 1), (1, 2),  -- ProBook: bestseller, new-arrival
    (2, 3),          -- StudyMate: sale
    (3, 1), (3, 2),  -- FlexPhone 128: bestseller, new-arrival
    (4, 4),          -- FlexPhone 256: bundle
    (5, 1), (5, 3),  -- Headphones: bestseller, sale
    (6, 2),          -- Earbuds: new-arrival
    (9, 3),          -- Refurb phone: sale
    (11,6),(11,8),   -- Mens tee: new-season, sustainable
    (12,6),(12,7);   -- Womens dress: new-season, limited-ed

-- -----------------------------------------------------------------------
-- ORDERS
-- -----------------------------------------------------------------------
INSERT INTO orders (tenant_id, user_id, order_number, status, subtotal, discount_amount, tax_amount, shipping_cost, total_amount, currency,
    shipping_name, shipping_address_line1, shipping_city, shipping_state, shipping_postal_code, shipping_country, placed_at) VALUES
    (1, 4, 'ORD-2024-00001', 'delivered', 1299.99, 0.00, 117.00, 0.00, 1416.99, 'USD',
        'Diana Lee', '123 Main St', 'Austin', 'TX', '78701', 'US', '2024-03-01 14:22:00'),
    (1, 4, 'ORD-2024-00002', 'delivered',  429.98, 0.00,  38.70,  9.99,  478.67, 'USD',
        'Diana Lee', '123 Main St', 'Austin', 'TX', '78701', 'US', '2024-03-15 09:11:00'),
    (1, 5, 'ORD-2024-00003', 'shipped',    899.99, 50.00,  81.00,  0.00,  930.99, 'USD',
        'Ethan Smith', '456 Oak Ave', 'Seattle', 'WA', '98101', 'US', '2024-04-01 17:45:00'),
    (1, NULL,'ORD-2024-00004','cancelled',  249.99,  0.00,  0.00,  0.00,  249.99, 'USD',
        'Guest User', '789 Pine Rd', 'Chicago', 'IL', '60601', 'US', '2024-04-05 11:00:00'),
    (2, 8, 'ORD-2024-00101', 'confirmed',  109.98,  0.00,  9.90,  5.99,  125.87, 'USD',
        'Priya Nair', '22 Fashion Ave', 'New York', 'NY', '10001', 'US', '2024-04-03 16:30:00');

-- -----------------------------------------------------------------------
-- ORDER ITEMS
-- -----------------------------------------------------------------------
INSERT INTO order_items (order_id, product_id, product_name, product_sku, unit_price, quantity, discount_percent, line_total) VALUES
    -- Order 1: ProBook laptop
    (1, 1, 'ProBook 15 Laptop', 'LAPTOP-PRO-15', 1299.99, 1, 0.00, 1299.99),
    -- Order 2: Headphones + USB-C cable
    (2, 5, 'SoundCloud Noise Cancelling Headphones', 'HDPH-NOISE-BT', 249.99, 1, 0.00, 249.99),
    (2, 7, 'USB-C to USB-C Cable 2m', 'CABLE-USBC-2M',  19.99, 9, 0.00, 179.91),
    -- Order 3: FlexPhone X1 (128GB)
    (3, 3, 'FlexPhone X1 (128GB)', 'PHONE-X1-128', 899.99, 1, 5.56, 849.99),
    -- Order 4: Cancelled — headphones
    (4, 5, 'SoundCloud Noise Cancelling Headphones', 'HDPH-NOISE-BT', 249.99, 1, 0.00, 249.99),
    -- Order 5: Tee + dress
    (5, 11, 'Classic Black Tee (M)',  'MENS-TEE-BLK-M', 29.99, 1, 0.00, 29.99),
    (5, 12, 'Floral Wrap Dress',      'WMNS-DRESS-FLR', 79.99, 1, 0.00, 79.99);

-- -----------------------------------------------------------------------
-- PAYMENTS
-- -----------------------------------------------------------------------
INSERT INTO payments (order_id, provider, provider_transaction_id, amount, currency, status, payment_method, card_last4, paid_at) VALUES
    (1, 'stripe', 'ch_3OhXKUA1B2C3D4E5F', 1416.99, 'USD', 'captured', 'card', '4242', '2024-03-01 14:23:00'),
    (2, 'stripe', 'ch_3OhXKUA6G7H8I9J0K', 478.67,  'USD', 'captured', 'card', '1234', '2024-03-15 09:12:00'),
    (3, 'paypal', 'PAYPAL-TXN-ABCDE12345', 930.99, 'USD', 'captured', 'wallet', NULL, '2024-04-01 17:46:00'),
    (4, 'stripe', 'ch_failed_attempt_001',  249.99, 'USD', 'failed',   'card', '9999', NULL),
    (5, 'stripe', 'ch_3OhXKUBZXY1234567', 125.87,  'USD', 'captured', 'card', '5678', '2024-04-03 16:31:00');

-- -----------------------------------------------------------------------
-- SHIPMENTS
-- -----------------------------------------------------------------------
INSERT INTO shipments (order_id, carrier, tracking_number, tracking_url, status, weight_grams, estimated_delivery_date, shipped_at, delivered_at) VALUES
    (1, 'FedEx', '794644823741',
     'https://www.fedex.com/apps/fedextrack/?trknbr=794644823741',
     'delivered', 1850, '2024-03-05', '2024-03-02 08:00:00', '2024-03-04 14:30:00'),

    (2, 'UPS', '1Z999AA10123456784',
     'https://www.ups.com/track?loc=en_US&tracknum=1Z999AA10123456784',
     'delivered', 375, '2024-03-19', '2024-03-16 09:00:00', '2024-03-18 11:15:00'),

    (3, 'DHL', '1234567890',
     'https://www.dhl.com/en/express/tracking.html?AWB=1234567890',
     'in_transit', 195, '2024-04-06', '2024-04-02 07:30:00', NULL),

    (5, 'USPS', '9400111899223067088758',
     'https://tools.usps.com/go/TrackConfirmAction?tLabels=9400111899223067088758',
     'packed', 550, '2024-04-08', NULL, NULL);

-- -----------------------------------------------------------------------
-- ANALYTICS: EVENTS (sample behavioral events)
-- -----------------------------------------------------------------------
INSERT INTO events (tenant_id, user_id, session_id, event_type, entity_type, entity_id, ip_address, referrer_url, page_url, occurred_at) VALUES
    (1, 4, 'sess_abc123', 'page_view',     NULL,      NULL, '192.168.1.10', 'https://google.com',            'https://acme.shopforge.io/',                  '2024-03-01 14:10:00'),
    (1, 4, 'sess_abc123', 'product_view',  'product', 1,    '192.168.1.10', 'https://acme.shopforge.io/',    'https://acme.shopforge.io/products/probook-15', '2024-03-01 14:12:00'),
    (1, 4, 'sess_abc123', 'add_to_cart',   'product', 1,    '192.168.1.10', NULL,                            'https://acme.shopforge.io/products/probook-15', '2024-03-01 14:15:00'),
    (1, 4, 'sess_abc123', 'purchase',      'order',   1,    '192.168.1.10', NULL,                            'https://acme.shopforge.io/checkout/success',    '2024-03-01 14:22:00'),
    (1, 5, 'sess_def456', 'page_view',     NULL,      NULL, '10.0.0.5',     'https://instagram.com',         'https://acme.shopforge.io/',                   '2024-04-01 17:30:00'),
    (1, 5, 'sess_def456', 'search',        NULL,      NULL, '10.0.0.5',     NULL,                            'https://acme.shopforge.io/search?q=phone',     '2024-04-01 17:32:00'),
    (1, 5, 'sess_def456', 'product_view',  'product', 3,    '10.0.0.5',     NULL,                            'https://acme.shopforge.io/products/flexphone-x1-128gb', '2024-04-01 17:35:00'),
    (1, 5, 'sess_def456', 'add_to_cart',   'product', 3,    '10.0.0.5',     NULL,                            'https://acme.shopforge.io/products/flexphone-x1-128gb', '2024-04-01 17:38:00'),
    (1, 5, 'sess_def456', 'purchase',      'order',   3,    '10.0.0.5',     NULL,                            'https://acme.shopforge.io/checkout/success',    '2024-04-01 17:45:00'),
    (1, NULL,'sess_anon1','page_view',     NULL,      NULL, '8.8.8.8',      'https://bing.com',              'https://acme.shopforge.io/',                    '2024-04-05 11:00:00'),
    (1, NULL,'sess_anon1','product_view',  'product', 5,    '8.8.8.8',      NULL,                            'https://acme.shopforge.io/products/soundcloud-nc-headphones', '2024-04-05 11:02:00');

-- -----------------------------------------------------------------------
-- ANALYTICS: SESSION LOGS
-- -----------------------------------------------------------------------
INSERT INTO session_logs (tenant_id, user_id, session_id, started_at, ended_at, duration_seconds, page_views, device_type, country_code, utm_source, utm_medium, utm_campaign) VALUES
    (1, 4,    'sess_abc123', '2024-03-01 14:10:00', '2024-03-01 14:24:00', 840, 4, 'desktop', 'US', 'google',    'organic', NULL),
    (1, 5,    'sess_def456', '2024-04-01 17:30:00', '2024-04-01 17:47:00', 1020, 5, 'mobile', 'US', 'instagram', 'social',  'spring-sale-2024'),
    (1, NULL, 'sess_anon1',  '2024-04-05 11:00:00', '2024-04-05 11:08:00', 480, 3, 'desktop', 'US', 'bing',      'cpc',     'electronics-q2');

-- -----------------------------------------------------------------------
-- ANALYTICS: METRICS (daily KPIs)
-- -----------------------------------------------------------------------
INSERT INTO metrics (tenant_id, metric_date, metric_name, metric_value, dimension_key) VALUES
    -- Revenue by day
    (1, '2024-03-01', 'revenue',           1416.99, NULL),
    (1, '2024-03-15', 'revenue',            478.67, NULL),
    (1, '2024-04-01', 'revenue',            930.99, NULL),
    -- Orders count
    (1, '2024-03-01', 'orders_count',          1.0, NULL),
    (1, '2024-03-15', 'orders_count',          1.0, NULL),
    (1, '2024-04-01', 'orders_count',          1.0, NULL),
    -- New users registrations
    (1, '2024-03-01', 'new_users',             2.0, NULL),
    -- Session metrics
    (1, '2024-03-01', 'page_views',            4.0, NULL),
    (1, '2024-04-01', 'page_views',            5.0, NULL),
    -- Breakdown by device type
    (1, '2024-03-01', 'page_views',            4.0, 'device:desktop'),
    (1, '2024-04-01', 'page_views',            5.0, 'device:mobile'),
    -- Breakdown by country
    (1, '2024-03-01', 'revenue',           1416.99, 'country:US'),
    (1, '2024-04-01', 'revenue',            930.99, 'country:US');
