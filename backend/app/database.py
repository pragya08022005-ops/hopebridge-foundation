"""The engine holds the connection pool; a Session is one conversation with the database."""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import get_settings

engine = create_engine(get_settings().database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Every table class inherits from this."""


def get_db() -> Iterator[Session]:
    """FastAPI dependency: a fresh session per request, always closed afterwards."""
    with SessionLocal() as session:
        yield session
