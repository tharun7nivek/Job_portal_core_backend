"""FastAPI dependency providers for route modules."""

from fastapi import Depends
from src.api.data.clients.postgres import database

# Dependency injection for database

def get_db_dependency():
    """Return the database dependency callable used by route handlers."""
    return database.get_db
