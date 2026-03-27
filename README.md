# Purchase Order (PO) Management System

Complete microservice implementation for ERP/MRP Purchase Order management using:

- **Backend:** Python + FastAPI
- **Database:** PostgreSQL (optional SQLite fallback for local development)
- **Frontend:** HTML + Bootstrap + Vanilla JavaScript
- **Auth:** JWT-based login

This project fulfills the assignment requirements for vendors, products, purchase orders, tax calculation, dynamic frontend rows, and secure APIs.

---

## 1) Assignment Requirement Coverage

### Backend (Python/PostgreSQL)
- RESTful API built with FastAPI
- PostgreSQL schema included in `sql/schema.sql`
- Entities implemented with proper PK/FK relationships:
  - `vendors`
  - `products`
  - `purchase_orders`
  - `purchase_order_items`

### Business Logic
- Purchase Order total auto-calculated
- 5% tax applied automatically
- Dynamic total computed from submitted items
- Stock validated before PO creation and reduced after successful creation

### API Requirements
- CRUD for Vendors
- CRUD for Products
- Create PO with multiple items
- Fetch all POs
- Fetch one PO with items

### Validations
- No negative/zero quantity
- Vendor must exist
- Product must exist
- Stock must be available
- Unique constraints:
  - Vendor name
  - Product SKU
  - PO reference number

### Error Handling
- `try/except` used on DB and service operations
- Clear HTTP status codes and JSON errors returned

### Frontend Requirements
- Dashboard to view all POs
- Create PO page with:
  - Vendor dropdown from API
  - Dynamic product rows (Add Row)
  - Quantity input and line-wise total
  - Auto subtotal + 5% tax + grand total
- Responsive Bootstrap UI

### Authentication
- JWT login endpoint with bearer token usage
- Temporary dev login endpoint (optional, controlled by env flag)

### Optional AI Feature
- Mock "Generate Description" button per item row in PO form

---

## 2) Project Structure

```text
assignment/
├── app/
│   ├── api/
│   │   ├── deps.py
│   │   └── routes/
│   │       ├── auth.py
│   │       ├── products.py
│   │       ├── purchase_orders.py
│   │       └── vendors.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── security.py
│   ├── models/
│   │   ├── product.py
│   │   ├── purchase_order.py
│   │   └── vendor.py
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── product.py
│   │   ├── purchase_order.py
│   │   └── vendor.py
│   └── services/
│       └── po_service.py
├── frontend/
│   ├── login.html
│   ├── login.js
│   ├── index.html
│   ├── dashboard.js
│   ├── create-po.html
│   ├── create-po.js
│   └── styles.css
├── sql/
│   └── schema.sql
├── .env.example
├── main.py
├── requirements.txt
└── README.md
```

---

## 3) Database Design

### Tables

1. **vendors**
   - `id` (PK)
   - `name` (unique)
   - `contact`
   - `rating` (0-5)

2. **products**
   - `id` (PK)
   - `name`
   - `sku` (unique)
   - `unit_price` (> 0)
   - `stock_level` (>= 0)

3. **purchase_orders**
   - `id` (PK)
   - `reference_no` (unique)
   - `vendor_id` (FK -> vendors.id)
   - `subtotal`
   - `tax_amount`
   - `total_amount`
   - `status`

4. **purchase_order_items**
   - `id` (PK)
   - `po_id` (FK -> purchase_orders.id)
   - `product_id` (FK -> products.id)
   - `quantity` (> 0)
   - `price` (> 0)

Schema file: `sql/schema.sql`

---

## 4) API Documentation

Base URL (local): `http://127.0.0.1:8000`

### Auth

- `POST /auth/login`
  - Body:
    ```json
    {
      "username": "admin",
      "password": "admin123"
    }
    ```
  - Response:
    ```json
    {
      "access_token": "<jwt>",
      "token_type": "bearer"
    }
    ```

- `POST /auth/temp-login` (development helper)
  - Returns JWT without credentials for temporary access
  - Enabled only when `ALLOW_TEMP_LOGIN=true`

### AI (Protected)

- `GET /ai/description?product_name=<name>`
  - Returns a mock structured 2-sentence description

### Vendors (Protected)

- `GET /vendors`
- `GET /vendors/{vendor_id}`
- `POST /vendors`
- `PUT /vendors/{vendor_id}`
- `DELETE /vendors/{vendor_id}`

Example create payload:
```json
{
  "name": "Acme Supplies",
  "contact": "acme@example.com",
  "rating": 4.5
}
```

### Products (Protected)

- `GET /products`
- `GET /products/{product_id}`
- `POST /products`
- `PUT /products/{product_id}`
- `DELETE /products/{product_id}`

Example create payload:
```json
{
  "name": "Steel Rod",
  "sku": "SR-100",
  "unit_price": 120.50,
  "stock_level": 50
}
```

### Purchase Orders (Protected)

- `POST /purchase-orders`
- `GET /purchase-orders`
- `GET /purchase-orders/{po_id}`

Example create payload:
```json
{
  "reference_no": "PO-1001",
  "vendor_id": 1,
  "status": "PENDING",
  "items": [
    {
      "product_id": 1,
      "quantity": 2
    }
  ]
}
```

> All routes except `/auth/login`, `/auth/temp-login`, `/health`, and frontend static files require:
> `Authorization: Bearer <token>`

Interactive docs:
- Swagger: `http://127.0.0.1:8000/docs`

---

## 5) Business Logic Details

For each PO:

1. Validate vendor exists
2. Validate each product exists
3. Validate quantity > 0
4. Validate stock availability
5. Compute:
   - `subtotal = sum(product.unit_price * item.quantity)`
   - `tax = subtotal * 0.05`
   - `total_amount = subtotal + tax`
6. Create PO and items
7. Decrement product stock levels

Tax logic is implemented in `app/services/po_service.py`.

---

## 6) Frontend Flow

### Login Page (`/frontend/login.html`)
- Normal login using username/password
- Temporary login button for quick dev access
- API base fallback logic for local environments

### Dashboard (`/frontend/index.html`)
- Fetches all purchase orders and vendors
- Displays PO table with reference, vendor, status, total, and item count

### Create PO (`/frontend/create-po.html`)
- Loads vendors and products from API
- Add/remove multiple item rows
- Shows unit price and available stock
- Calculates subtotal/tax/grand total live
- Includes optional mock AI description button per row

---

## 7) Setup and Run Instructions

### Prerequisites
- Python 3.10+
- PostgreSQL 13+ (recommended)

### Step 1: Clone / open project
Open folder:
`c:\Users\ROHIT KUMAR\OneDrive\Desktop\assignment`

### Step 2: Install dependencies
```bash
py -3 -m pip install -r requirements.txt
```

### Step 3: Configure environment
Create `.env` from `.env.example`:

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/po_management
ALLOW_SQLITE_FALLBACK=false
JWT_SECRET_KEY=replace_with_strong_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=120
APP_USERNAME=admin
APP_PASSWORD=admin123
ALLOW_TEMP_LOGIN=true
```

### Step 4: (Optional) Create PostgreSQL DB
```sql
CREATE DATABASE po_management;
```

Apply schema manually if needed:
```bash
psql -U postgres -d po_management -f sql/schema.sql
```

### Step 5: Run backend (required command)
```bash
uvicorn main:app --reload
```
or on Windows:
```bash
py -3 -m uvicorn main:app --reload
```

### Step 6: Open app
- Login page: `http://127.0.0.1:8000/frontend/login.html`
- API docs: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

---

## 8) Database Fallback (Reliability Feature)

SQLite fallback is disabled by default to keep PostgreSQL-first behavior.

- Tries PostgreSQL from `DATABASE_URL`
- If unavailable/invalid credentials and `ALLOW_SQLITE_FALLBACK=true`, switches to:
  - `sqlite:///./po_management_fallback.db`

Check active mode in `/health` response:
- `database_url`
- `using_fallback_database`

This ensures login and full CRUD flow still work while Postgres is being configured.

---

## 9) Validation and Error Handling Summary

- Strong request validation with Pydantic schemas
- Entity existence checks for vendor/product
- Positive checks for quantity
- Stock checks before PO creation
- Order amounts are calculated only on backend (frontend totals are preview-only)
- Duplicate key handling for name/SKU/reference number
- Consistent HTTP error responses (`400`, `401`, `404`, `500`)
- Safe frontend response parsing for non-JSON/empty responses

---

## 10) Default Credentials

From `.env`:

- Username: `admin`
- Password: `admin123`

Temporary development login is available via the button on login page.

---

## 11) Quick Smoke Test Checklist

1. Start server with `uvicorn main:app --reload`
2. Open login page and sign in
3. Create one vendor via API docs or API client
4. Create one product with stock > 0
5. Create a PO with that product and quantity <= stock
6. Verify dashboard shows the new PO and total includes 5% tax

---

## 12) Notes for Production Hardening

- Replace demo credentials with secure user store
- Disable/remove `/auth/temp-login` in production
- Restrict CORS origins
- Add Alembic migrations
- Add unit/integration tests and CI pipeline
