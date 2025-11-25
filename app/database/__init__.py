"""
Database package for the Weekly Newsletter System.
"""

from app.database.db_manager import (
    DatabaseManager,
    get_db_manager,
    initialize_database,
)

__all__ = [
    'DatabaseManager',
    'get_db_manager',
    'initialize_database',
]
