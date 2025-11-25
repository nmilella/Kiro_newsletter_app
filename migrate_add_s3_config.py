"""
Migration script to add S3 configuration tables and fields.
"""
import sqlite3

def migrate_database():
    """Add S3 configuration table and s3_upload_enabled column."""
    conn = sqlite3.connect('data/newsletter.db')
    cursor = conn.cursor()
    
    try:
        # Check if s3_config table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='s3_config'")
        table_exists = cursor.fetchone() is not None
        
        if not table_exists:
            print("Creating s3_config table...")
            cursor.execute("""
                CREATE TABLE s3_config (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    aws_access_key_id_encrypted TEXT,
                    aws_secret_access_key_encrypted TEXT,
                    aws_region TEXT DEFAULT 'eu-south-1',
                    s3_bucket_name TEXT,
                    s3_path_prefix TEXT DEFAULT 'newsletters/',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("✅ s3_config table created")
        else:
            print("ℹ️ s3_config table already exists")
        
        # Check if s3_upload_enabled column exists in system_config
        cursor.execute("PRAGMA table_info(system_config)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 's3_upload_enabled' not in columns:
            print("Adding s3_upload_enabled column to system_config...")
            cursor.execute("""
                ALTER TABLE system_config 
                ADD COLUMN s3_upload_enabled BOOLEAN DEFAULT 0
            """)
            print("✅ s3_upload_enabled column added")
        else:
            print("ℹ️ s3_upload_enabled column already exists")
        
        conn.commit()
        print("\n✅ Migration successful!")
        print("\nS3 Configuration:")
        print("  - s3_config table created/verified")
        print("  - s3_upload_enabled column added/verified")
        print("  - Default: S3 upload disabled")
        print("\nNext steps:")
        print("  1. Configure S3 settings in the S3 Settings page")
        print("  2. Enable S3 upload toggle")
        print("  3. Generate a newsletter to test S3 upload")
    
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
