from fastapi import Depends
from src.api.data.clients.postgres import database

# Dependency injection for database

def get_db_dependency():
    return database.get_db