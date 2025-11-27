"""
Migration script to change S3 config from encrypted to unencrypted storage.
This solves the "failed to decrypt S3 configuration" error when using different Docker images.
"""

import sqlite3
import os
from pathlib import Path

# Get database path
db_path = os.getenv('DATABASE_PATH', 'data/newsletter.db')

print("🔄 S3 Configuration Migration")
print("=" * 60)
print(f"Database: {db_path}")

# Check if database exists
if not Path(db_path).exists():
    print(f"❌ ERROR: Database not found at {db_path}")
    exit(1)

# Connect to database
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

try:
    # Check current schema
    cursor.execute("PRAGMA table_info(s3_config)")
    columns = {row['name']: row for row in cursor.fetchall()}
    
    if 'aws_access_key_id_encrypted' in columns:
        print("📋 Current schema uses ENCRYPTED columns")
        print("🔄 Migrating to UNENCRYPTED columns...")
        
        # Create new table with unencrypted columns
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS s3_config_new (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                aws_access_key_id TEXT,
                aws_secret_access_key TEXT,
                aws_region TEXT DEFAULT 'eu-south-1',
                s3_bucket_name TEXT,
                s3_path_prefix TEXT DEFAULT 'newsletters/',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Drop old table
        cursor.execute("DROP TABLE IF EXISTS s3_config")
        
        # Rename new table
        cursor.execute("ALTER TABLE s3_config_new RENAME TO s3_config")
        
        conn.commit()
        
        print("✅ Migration completed successfully!")
        print("ℹ️  Old encrypted data has been removed")
        print("ℹ️  Please reconfigure S3 in the web interface")
        
    elif 'aws_access_key_id' in columns:
        print("✅ Schema already uses UNENCRYPTED columns")
        print("ℹ️  No migration needed")
    else:
        print("❌ ERROR: Unexpected schema")
        print("   Please check the s3_config table structure")
    
except sqlite3.Error as e:
    print(f"❌ Database error: {e}")
    conn.rollback()
finally:
    conn.close()

print("\n📋 Next steps:")
print("1. Restart the application: docker-compose restart")
print("2. Go to S3 Settings page")
print("3. Enter your AWS credentials")
print("4. Click 'Save Configuration'")
print("\n" + "=" * 60)
