"""
Database manager for the Weekly Newsletter System.
Handles database connection, initialization, and table creation.
"""

import sqlite3
import os
from pathlib import Path
from typing import Optional
from contextlib import contextmanager

from app.database.schema import ALL_TABLES


class DatabaseManager:
    """Manages SQLite database connection and initialization."""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the database manager.
        
        Args:
            db_path: Path to the SQLite database file. 
                    If None, uses DATABASE_PATH env var or default path.
        """
        if db_path is None:
            db_path = os.getenv('DATABASE_PATH', 'data/newsletter.db')
        
        self.db_path = db_path
        self._ensure_directory_exists()
    
    def _ensure_directory_exists(self):
        """Ensure the directory for the database file exists."""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections.
        
        Yields:
            sqlite3.Connection: Database connection object
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def initialize_database(self):
        """
        Initialize the database by creating all required tables.
        This operation is idempotent - tables are only created if they don't exist.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            for table_sql in ALL_TABLES:
                cursor.execute(table_sql)
            
            conn.commit()
    
    def execute_query(self, query: str, params: tuple = ()):
        """
        Execute a query and return results.
        
        Args:
            query: SQL query to execute
            params: Query parameters
            
        Returns:
            List of rows as sqlite3.Row objects
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()
    
    def execute_update(self, query: str, params: tuple = ()):
        """
        Execute an INSERT, UPDATE, or DELETE query.
        
        Args:
            query: SQL query to execute
            params: Query parameters
            
        Returns:
            Number of affected rows
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount
    
    def execute_insert(self, query: str, params: tuple = ()):
        """
        Execute an INSERT query and return the last inserted row ID.
        
        Args:
            query: SQL INSERT query to execute
            params: Query parameters
            
        Returns:
            ID of the inserted row
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.lastrowid


# Global database manager instance
_db_manager: Optional[DatabaseManager] = None


def get_db_manager() -> DatabaseManager:
    """
    Get the global database manager instance.
    Creates it if it doesn't exist.
    
    Returns:
        DatabaseManager: The global database manager instance
    """
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager


def initialize_database():
    """
    Initialize the database on application startup.
    This should be called when the application starts.
    """
    db_manager = get_db_manager()
    db_manager.initialize_database()
    
    # Seed default data
    from app.database.seed_data import seed_default_api_sources
    seed_default_api_sources()
