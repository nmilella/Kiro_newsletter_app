"""
Configuration management service for the Weekly Newsletter System.
Handles CRUD operations on configuration tables.
"""

import os
from typing import List, Optional, Dict, Any
from cryptography.fernet import Fernet

from app.database.db_manager import get_db_manager
from app.models.smtp_config import SMTPConfig
from app.models.api_source import APISource
from app.utils.logger import get_logger


logger = get_logger(__name__)


class ConfigurationService:
    """Service for managing system configuration."""
    
    def __init__(self):
        """Initialize the configuration service."""
        self.db_manager = get_db_manager()
        self._encryption_key = self._get_or_create_encryption_key()
        self._cipher = Fernet(self._encryption_key)
    
    def _get_or_create_encryption_key(self) -> bytes:
        """
        Get encryption key from environment or generate a new one.
        
        Returns:
            bytes: Fernet encryption key
        """
        key_str = os.getenv('ENCRYPTION_KEY')
        if key_str:
            return key_str.encode()
        else:
            # Generate a new key if not provided
            return Fernet.generate_key()
    
    def _encrypt_password(self, password: str) -> str:
        """
        Encrypt a password using Fernet symmetric encryption.
        
        Args:
            password: Plain text password
            
        Returns:
            str: Encrypted password as string
        """
        encrypted_bytes = self._cipher.encrypt(password.encode())
        return encrypted_bytes.decode()
    
    def _decrypt_password(self, encrypted_password: str) -> str:
        """
        Decrypt a password using Fernet symmetric encryption.
        
        Args:
            encrypted_password: Encrypted password string
            
        Returns:
            str: Decrypted plain text password
        """
        decrypted_bytes = self._cipher.decrypt(encrypted_password.encode())
        return decrypted_bytes.decode()
    
    # Macro Arguments methods
    
    def add_macro_argument(self, argument: str) -> bool:
        """
        Add a macro argument to the database.
        
        Args:
            argument: The macro argument text to add
            
        Returns:
            bool: True if added successfully, False if already exists
        """
        try:
            query = "INSERT INTO macro_arguments (argument) VALUES (?)"
            self.db_manager.execute_insert(query, (argument,))
            logger.info(f"Added macro argument: {argument}")
            return True
        except Exception as e:
            # Unique constraint violation or other error
            logger.warning(f"Failed to add macro argument '{argument}': {str(e)}")
            return False
    
    def remove_macro_argument(self, argument: str) -> bool:
        """
        Remove a macro argument from the database.
        
        Args:
            argument: The macro argument text to remove
            
        Returns:
            bool: True if removed successfully, False otherwise
        """
        query = "DELETE FROM macro_arguments WHERE argument = ?"
        rows_affected = self.db_manager.execute_update(query, (argument,))
        return rows_affected > 0
    
    def get_all_macro_arguments(self) -> List[str]:
        """
        Get all macro arguments from the database.
        
        Returns:
            List[str]: List of macro argument strings
        """
        query = "SELECT argument FROM macro_arguments ORDER BY created_at"
        rows = self.db_manager.execute_query(query)
        return [row['argument'] for row in rows]
    
    # Email methods
    
    def add_email(self, email: str) -> bool:
        """
        Add an email address to the mailing list.
        
        Args:
            email: The email address to add
            
        Returns:
            bool: True if added successfully, False if already exists
        """
        try:
            query = "INSERT INTO mailing_list (email) VALUES (?)"
            self.db_manager.execute_insert(query, (email,))
            return True
        except Exception:
            # Unique constraint violation or other error
            return False
    
    def remove_email(self, email: str) -> bool:
        """
        Remove an email address from the mailing list.
        
        Args:
            email: The email address to remove
            
        Returns:
            bool: True if removed successfully, False otherwise
        """
        query = "DELETE FROM mailing_list WHERE email = ?"
        rows_affected = self.db_manager.execute_update(query, (email,))
        return rows_affected > 0
    
    def get_all_emails(self) -> List[str]:
        """
        Get all email addresses from the mailing list.
        
        Returns:
            List[str]: List of email addresses
        """
        query = "SELECT email FROM mailing_list ORDER BY created_at"
        rows = self.db_manager.execute_query(query)
        return [row['email'] for row in rows]
    
    # API Source methods
    
    def enable_api_source(self, source_id: int) -> bool:
        """
        Enable an API source.
        
        Args:
            source_id: The ID of the API source to enable
            
        Returns:
            bool: True if enabled successfully, False otherwise
        """
        query = "UPDATE news_api_sources SET enabled = 1 WHERE id = ?"
        rows_affected = self.db_manager.execute_update(query, (source_id,))
        return rows_affected > 0
    
    def disable_api_source(self, source_id: int) -> bool:
        """
        Disable an API source.
        
        Args:
            source_id: The ID of the API source to disable
            
        Returns:
            bool: True if disabled successfully, False otherwise
        """
        query = "UPDATE news_api_sources SET enabled = 0 WHERE id = ?"
        rows_affected = self.db_manager.execute_update(query, (source_id,))
        return rows_affected > 0
    
    def get_enabled_api_sources(self) -> List[APISource]:
        """
        Get all enabled API sources.
        
        Returns:
            List[APISource]: List of enabled API sources
        """
        query = """
            SELECT id, name, api_url, api_key, enabled, is_custom 
            FROM news_api_sources 
            WHERE enabled = 1
            ORDER BY created_at
        """
        rows = self.db_manager.execute_query(query)
        return [
            APISource(
                id=row['id'],
                name=row['name'],
                api_url=row['api_url'],
                api_key=row['api_key'],
                enabled=bool(row['enabled']),
                is_custom=bool(row['is_custom'])
            )
            for row in rows
        ]
    
    def get_all_api_sources(self) -> List[APISource]:
        """
        Get all API sources (enabled and disabled).
        
        Returns:
            List[APISource]: List of all API sources
        """
        query = """
            SELECT id, name, api_url, api_key, enabled, is_custom 
            FROM news_api_sources 
            ORDER BY created_at
        """
        rows = self.db_manager.execute_query(query)
        return [
            APISource(
                id=row['id'],
                name=row['name'],
                api_url=row['api_url'],
                api_key=row['api_key'],
                enabled=bool(row['enabled']),
                is_custom=bool(row['is_custom'])
            )
            for row in rows
        ]
    
    def update_api_key(self, source_id: int, api_key: str) -> bool:
        """
        Update the API key for an API source.
        
        Args:
            source_id: The ID of the API source
            api_key: The new API key
            
        Returns:
            bool: True if updated successfully, False otherwise
        """
        query = "UPDATE news_api_sources SET api_key = ? WHERE id = ?"
        rows_affected = self.db_manager.execute_update(query, (api_key, source_id))
        return rows_affected > 0
    
    def add_custom_api_source(self, name: str, api_url: str, api_key: Optional[str] = None) -> bool:
        """
        Add a custom API source.
        
        Args:
            name: Name of the API source
            api_url: URL of the API endpoint
            api_key: Optional API key
            
        Returns:
            bool: True if added successfully, False otherwise
        """
        try:
            query = """
                INSERT INTO news_api_sources (name, api_url, api_key, enabled, is_custom)
                VALUES (?, ?, ?, 1, 1)
            """
            self.db_manager.execute_insert(query, (name, api_url, api_key))
            return True
        except Exception:
            return False
    
    # SMTP Configuration methods
    
    def save_smtp_config(self, smtp_config: SMTPConfig) -> bool:
        """
        Save SMTP configuration with encrypted password.
        
        Args:
            smtp_config: SMTPConfig object with plain text password
            
        Returns:
            bool: True if saved successfully, False otherwise
        """
        encrypted_password = self._encrypt_password(smtp_config.password)
        
        # Use INSERT OR REPLACE to handle the single-row constraint
        query = """
            INSERT OR REPLACE INTO smtp_config (id, host, port, username, password_encrypted, updated_at)
            VALUES (1, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """
        try:
            self.db_manager.execute_update(
                query,
                (smtp_config.host, smtp_config.port, smtp_config.username, encrypted_password)
            )
            logger.info(f"SMTP configuration saved for host: {smtp_config.host}")
            return True
        except Exception as e:
            logger.error(f"Failed to save SMTP configuration: {str(e)}")
            return False
    
    def get_smtp_config(self) -> Optional[SMTPConfig]:
        """
        Get SMTP configuration with decrypted password.
        
        Returns:
            Optional[SMTPConfig]: SMTPConfig object with decrypted password, or None if not configured
        """
        query = "SELECT host, port, username, password_encrypted FROM smtp_config WHERE id = 1"
        rows = self.db_manager.execute_query(query)
        
        if not rows:
            return None
        
        row = rows[0]
        decrypted_password = self._decrypt_password(row['password_encrypted'])
        
        return SMTPConfig(
            host=row['host'],
            port=row['port'],
            username=row['username'],
            password=decrypted_password
        )
    
    # System Configuration methods
    
    def set_auto_email_enabled(self, enabled: bool) -> bool:
        """
        Set whether automatic email sending is enabled.
        
        Args:
            enabled: True to enable, False to disable
            
        Returns:
            bool: True if set successfully, False otherwise
        """
        # Ensure system_config row exists
        self._ensure_system_config_exists()
        
        query = """
            UPDATE system_config 
            SET auto_email_enabled = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = 1
        """
        try:
            self.db_manager.execute_update(query, (1 if enabled else 0,))
            return True
        except Exception:
            return False
    
    def get_auto_email_enabled(self) -> bool:
        """
        Get whether automatic email sending is enabled.
        
        Returns:
            bool: True if enabled, False if disabled or not configured
        """
        self._ensure_system_config_exists()
        
        query = "SELECT auto_email_enabled FROM system_config WHERE id = 1"
        rows = self.db_manager.execute_query(query)
        
        if not rows:
            return True  # Default to enabled
        
        return bool(rows[0]['auto_email_enabled'])
    
    def save_schedule(self, day_of_week: int, hour: int, minute: int, enabled: bool = True) -> bool:
        """
        Save newsletter generation schedule.
        
        Args:
            day_of_week: Day of week (0=Monday, 6=Sunday)
            hour: Hour (0-23)
            minute: Minute (0-59)
            enabled: Whether the schedule is enabled
            
        Returns:
            bool: True if saved successfully, False otherwise
        """
        self._ensure_system_config_exists()
        
        query = """
            UPDATE system_config 
            SET schedule_enabled = ?, schedule_day_of_week = ?, schedule_hour = ?, 
                schedule_minute = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = 1
        """
        try:
            self.db_manager.execute_update(
                query,
                (1 if enabled else 0, day_of_week, hour, minute)
            )
            return True
        except Exception:
            return False
    
    def get_schedule(self) -> Optional[Dict[str, Any]]:
        """
        Get newsletter generation schedule.
        
        Returns:
            Optional[Dict]: Dictionary with schedule details, or None if not configured
        """
        self._ensure_system_config_exists()
        
        query = """
            SELECT schedule_enabled, schedule_day_of_week, schedule_hour, schedule_minute 
            FROM system_config 
            WHERE id = 1
        """
        rows = self.db_manager.execute_query(query)
        
        if not rows:
            return None
        
        row = rows[0]
        return {
            'enabled': bool(row['schedule_enabled']),
            'day_of_week': row['schedule_day_of_week'],
            'hour': row['schedule_hour'],
            'minute': row['schedule_minute']
        }
    
    def set_max_articles_per_newsletter(self, max_articles: int) -> bool:
        """
        Set the maximum number of articles per newsletter.
        
        Args:
            max_articles: Maximum number of articles (must be > 0)
            
        Returns:
            bool: True if set successfully, False otherwise
        """
        if max_articles <= 0:
            logger.warning(f"Invalid max_articles value: {max_articles}. Must be > 0")
            return False
        
        self._ensure_system_config_exists()
        
        query = """
            UPDATE system_config 
            SET max_articles_per_newsletter = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = 1
        """
        try:
            self.db_manager.execute_update(query, (max_articles,))
            logger.info(f"Max articles per newsletter set to: {max_articles}")
            return True
        except Exception as e:
            logger.error(f"Failed to set max articles: {str(e)}")
            return False
    
    def get_max_articles_per_newsletter(self) -> int:
        """
        Get the maximum number of articles per newsletter.
        
        Returns:
            int: Maximum number of articles (default: 5)
        """
        self._ensure_system_config_exists()
        
        query = "SELECT max_articles_per_newsletter FROM system_config WHERE id = 1"
        rows = self.db_manager.execute_query(query)
        
        if not rows or rows[0]['max_articles_per_newsletter'] is None:
            return 5  # Default value
        
        return rows[0]['max_articles_per_newsletter']
    
    def _ensure_system_config_exists(self):
        """Ensure the system_config row exists with default values."""
        query = """
            INSERT OR IGNORE INTO system_config (id, auto_email_enabled, schedule_enabled, max_articles_per_newsletter, s3_upload_enabled, local_storage_enabled, local_storage_path)
            VALUES (1, 1, 0, 5, 0, 1, 'pdfs')
        """
        self.db_manager.execute_update(query)
    
    # S3 Configuration methods
    
    def save_s3_config(self, aws_access_key_id: str, aws_secret_access_key: str, 
                       aws_region: str, s3_bucket_name: str, s3_path_prefix: str = 'newsletters/') -> bool:
        """
        Save S3 configuration with encrypted credentials.
        
        Args:
            aws_access_key_id: AWS Access Key ID
            aws_secret_access_key: AWS Secret Access Key
            aws_region: AWS Region (e.g., 'eu-south-1')
            s3_bucket_name: S3 Bucket Name
            s3_path_prefix: Path prefix in bucket (default: 'newsletters/')
            
        Returns:
            bool: True if saved successfully, False otherwise
        """
        try:
            # Encrypt credentials
            encrypted_access_key = self._encrypt_password(aws_access_key_id)
            encrypted_secret_key = self._encrypt_password(aws_secret_access_key)
            
            # Ensure path prefix ends with /
            if s3_path_prefix and not s3_path_prefix.endswith('/'):
                s3_path_prefix += '/'
            
            # Use INSERT OR REPLACE to handle the single-row constraint
            query = """
                INSERT OR REPLACE INTO s3_config 
                (id, aws_access_key_id_encrypted, aws_secret_access_key_encrypted, 
                 aws_region, s3_bucket_name, s3_path_prefix, updated_at)
                VALUES (1, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """
            self.db_manager.execute_update(
                query,
                (encrypted_access_key, encrypted_secret_key, aws_region, s3_bucket_name, s3_path_prefix)
            )
            logger.info(f"S3 configuration saved for bucket: {s3_bucket_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to save S3 configuration: {str(e)}")
            return False
    
    def get_s3_config(self):
        """
        Get S3 configuration with decrypted credentials.
        
        Returns:
            Optional[S3Config]: S3Config object with decrypted credentials, or None if not configured
        """
        from app.models.s3_config import S3Config
        
        query = """
            SELECT aws_access_key_id_encrypted, aws_secret_access_key_encrypted, 
                   aws_region, s3_bucket_name, s3_path_prefix 
            FROM s3_config 
            WHERE id = 1
        """
        rows = self.db_manager.execute_query(query)
        
        if not rows:
            return None
        
        row = rows[0]
        
        try:
            # Decrypt credentials
            decrypted_access_key = self._decrypt_password(row['aws_access_key_id_encrypted'])
            decrypted_secret_key = self._decrypt_password(row['aws_secret_access_key_encrypted'])
            
            return S3Config(
                aws_access_key_id=decrypted_access_key,
                aws_secret_access_key=decrypted_secret_key,
                aws_region=row['aws_region'],
                s3_bucket_name=row['s3_bucket_name'],
                s3_path_prefix=row['s3_path_prefix']
            )
        except Exception as e:
            logger.error(f"Failed to decrypt S3 configuration: {str(e)}")
            return None
    
    def set_s3_upload_enabled(self, enabled: bool) -> bool:
        """
        Set whether S3 upload is enabled.
        
        Args:
            enabled: True to enable, False to disable
            
        Returns:
            bool: True if set successfully, False otherwise
        """
        self._ensure_system_config_exists()
        
        query = """
            UPDATE system_config 
            SET s3_upload_enabled = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = 1
        """
        try:
            self.db_manager.execute_update(query, (1 if enabled else 0,))
            logger.info(f"S3 upload {'enabled' if enabled else 'disabled'}")
            return True
        except Exception as e:
            logger.error(f"Failed to set S3 upload enabled: {str(e)}")
            return False
    
    def get_s3_upload_enabled(self) -> bool:
        """
        Get whether S3 upload is enabled.
        
        Returns:
            bool: True if enabled, False if disabled or not configured
        """
        self._ensure_system_config_exists()
        
        query = "SELECT s3_upload_enabled FROM system_config WHERE id = 1"
        rows = self.db_manager.execute_query(query)
        
        if not rows or rows[0]['s3_upload_enabled'] is None:
            return False  # Default to disabled
        
        return bool(rows[0]['s3_upload_enabled'])
    
    # Local Storage Configuration methods
    
    def set_local_storage_enabled(self, enabled: bool) -> bool:
        """
        Set whether local storage is enabled.
        
        Args:
            enabled: True to enable, False to disable
            
        Returns:
            bool: True if set successfully, False otherwise
        """
        self._ensure_system_config_exists()
        
        query = """
            UPDATE system_config 
            SET local_storage_enabled = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = 1
        """
        try:
            self.db_manager.execute_update(query, (1 if enabled else 0,))
            logger.info(f"Local storage {'enabled' if enabled else 'disabled'}")
            return True
        except Exception as e:
            logger.error(f"Failed to set local storage enabled: {str(e)}")
            return False
    
    def get_local_storage_enabled(self) -> bool:
        """
        Get whether local storage is enabled.
        
        Returns:
            bool: True if enabled, False if disabled (default: True)
        """
        self._ensure_system_config_exists()
        
        query = "SELECT local_storage_enabled FROM system_config WHERE id = 1"
        rows = self.db_manager.execute_query(query)
        
        if not rows or rows[0]['local_storage_enabled'] is None:
            return True  # Default to enabled
        
        return bool(rows[0]['local_storage_enabled'])
    
    def set_local_storage_path(self, path: str) -> bool:
        """
        Set the local storage path for PDFs.
        
        Args:
            path: Path where PDFs will be saved (e.g., 'pdfs', '/app/pdfs', 'newsletters/2025')
            
        Returns:
            bool: True if set successfully, False otherwise
        """
        if not path or not path.strip():
            logger.warning("Invalid local storage path: empty string")
            return False
        
        self._ensure_system_config_exists()
        
        query = """
            UPDATE system_config 
            SET local_storage_path = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = 1
        """
        try:
            self.db_manager.execute_update(query, (path.strip(),))
            logger.info(f"Local storage path set to: {path}")
            return True
        except Exception as e:
            logger.error(f"Failed to set local storage path: {str(e)}")
            return False
    
    def get_local_storage_path(self) -> str:
        """
        Get the local storage path for PDFs.
        
        Returns:
            str: Path where PDFs will be saved (default: 'pdfs')
        """
        self._ensure_system_config_exists()
        
        query = "SELECT local_storage_path FROM system_config WHERE id = 1"
        rows = self.db_manager.execute_query(query)
        
        if not rows or not rows[0]['local_storage_path']:
            return 'pdfs'  # Default path
        
        return rows[0]['local_storage_path']
