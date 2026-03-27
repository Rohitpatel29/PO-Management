from pathlib import Path
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text

from app.api.routes.ai import router as ai_router
from app.api.routes.auth import router as auth_router
from app.api.routes.products import router as products_router
from app.api.routes.purchase_orders import router as purchase_orders_router
from app.api.routes.vendors import router as vendors_router
from app.core.database import Base, active_database_url, engine, using_fallback_database
from app.models import product, purchase_order, vendor  # noqa: F401


app = FastAPI(title="PO Management Service", version="1.0.0")
logger = logging.getLogger(__name__)
db_startup_ready = False

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(ai_router)
app.include_router(vendors_router)
app.include_router(products_router)
app.include_router(purchase_orders_router)


@app.on_event("startup")
def on_startup():
    global db_startup_ready
    try:
        # Create tables during local startup for quick setup.
        Base.metadata.create_all(bind=engine)
        # Lightweight schema evolution for existing local databases.
        inspector = inspect(engine)
        po_columns = {col["name"] for col in inspector.get_columns("purchase_orders")}
        with engine.begin() as connection:
            if "subtotal" not in po_columns:
                connection.execute(text("ALTER TABLE purchase_orders ADD COLUMN subtotal NUMERIC(12,2) NOT NULL DEFAULT 0"))
            if "tax_amount" not in po_columns:
                connection.execute(text("ALTER TABLE purchase_orders ADD COLUMN tax_amount NUMERIC(12,2) NOT NULL DEFAULT 0"))
        db_startup_ready = True
    except Exception as exc:
        # Keep API booting so auth/frontend can still load and show meaningful errors.
        db_startup_ready = False
        logger.exception("Database initialization failed at startup: %s", exc)


frontend_dir = Path(__file__).parent / "frontend"
app.mount("/frontend", StaticFiles(directory=frontend_dir), name="frontend")


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/frontend/login.html")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "database_ready": db_startup_ready,
        "database_url": active_database_url,
        "using_fallback_database": using_fallback_database,
    }
