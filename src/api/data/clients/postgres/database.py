"""Async SQLAlchemy engine and session utilities for the core backend."""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from src.api.config import dbconfig

SQLALCHEMY_DATABASE_URL = (
    f"postgresql+asyncpg://{dbconfig.settings.database_username}:{dbconfig.settings.database_password}"
    f"@{dbconfig.settings.database_hostname}:{dbconfig.settings.database_port}/{dbconfig.settings.database_name}"
)

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    echo=True,
)

Base = declarative_base()

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    class_=AsyncSession,
)


async def get_db():
    """Yield a database session and roll back on unhandled errors."""
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
