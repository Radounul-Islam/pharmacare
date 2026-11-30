"""SQLAlchemy ORM engine, session factory, and database initialization."""

from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "pharmacy.db"
DATABASE_URL = f"sqlite:///{DEFAULT_DB_PATH}"


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


def create_db_engine(database_url: str = DATABASE_URL):
    """Create a SQLAlchemy engine with SQLite foreign-key enforcement."""
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return engine


engine = create_db_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db(target_engine=engine) -> None:
    """Create all ORM tables if they do not exist."""
    import app.models.orm_models  # noqa: F401

    Base.metadata.create_all(bind=target_engine)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a SQLAlchemy ORM Session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
