import logging

from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings


logger = logging.getLogger(__name__)
fallback_database_url = "sqlite:///./po_management_fallback.db"


def _build_engine():
    primary_engine = create_engine(settings.database_url, pool_pre_ping=True)
    try:
        with primary_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info("Connected to primary database.")
        return primary_engine, settings.database_url, False
    except Exception as exc:
        if not settings.allow_sqlite_fallback:
            raise RuntimeError(
                "Primary database is unreachable and ALLOW_SQLITE_FALLBACK is false. "
                "Fix DATABASE_URL or enable fallback explicitly for local development."
            ) from exc
        logger.warning("Primary database unreachable, switching to SQLite fallback: %s", exc)
        sqlite_engine = create_engine(
            fallback_database_url,
            connect_args={"check_same_thread": False},
            pool_pre_ping=True,
        )
        return sqlite_engine, fallback_database_url, True


engine, active_database_url, using_fallback_database = _build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
