# ShopForge SaaS — Sample Backend

A realistic multi-tenant SaaS e-commerce platform backend designed to test and demonstrate the **Repo2Data AI** schema discovery agent.

## 🗃️ Overview

This repository simulates a production-grade backend for a multi-tenant SaaS platform called **ShopForge**. It provides a rich set of database artifacts for the AI agent to analyze:

- **12 Database Tables** with realistic business logic
- **SQLAlchemy ORM models** (Python)
- **Raw SQL DDL & Seed scripts**
- **Alembic migration history**
- **FastAPI REST API**
- **Complex relationships**: self-referencing, many-to-many, polymorphic

## 🏗️ Architecture

```
Multi-tenant SaaS E-Commerce
├── Identity Layer:  Tenant → User → Role → Permission
├── Catalog Layer:   Category (tree) → Product → Tag (M2M)
├── Commerce Layer:  Order → OrderItem → Payment → Shipment
└── Analytics Layer: Event → SessionLog → Metric
```

## 📦 Database Tables

| Table | Description | Key Relationships |
|---|---|---|
| `tenants` | Root SaaS tenant entity | Root |
| `roles` | User roles per tenant | → tenants |
| `users` | Platform users | → tenants, roles |
| `permissions` | System permissions | M2M with roles |
| `categories` | Product categories (tree) | Self-referencing |
| `products` | Product catalog | → tenants, categories |
| `tags` | Product labels | M2M with products |
| `orders` | Customer orders | → users, tenants |
| `order_items` | Line items in orders | → orders, products |
| `payments` | Payment transactions | → orders |
| `shipments` | Fulfilment & shipping | → orders |
| `events` | Analytics events | → users, tenants |

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database (SQLite by default)
alembic upgrade head

# Seed sample data
python -m app.seed

# Run the API server
uvicorn app.main:app --reload
```

## 🔗 API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/tenants` | List all tenants |
| GET | `/users` | List users |
| GET | `/products` | List products |
| GET | `/orders` | List orders |
| POST | `/orders` | Create an order |

## 🌍 Configuration

Set environment variables or edit `app/config.py`:

```bash
DATABASE_URL=sqlite:///./shopforge.db  # SQLite (default)
# DATABASE_URL=postgresql://user:pass@localhost:5432/shopforge  # PostgreSQL
```

## 📐 Schema Diagram

The Repo2Data AI agent will automatically discover and visualize the full schema from the code in this repository.
