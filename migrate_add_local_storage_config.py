"""
Migration script to add local storage configuration fields.
"""
import sqlite3

def migrate_database():
    """Add local_storage_enabled and local_storage_path columns to system_config."""
    conn = sqlite3.connect('data/newsletter.db')
    cursor = conn.cursor()
    
    try:
        # Check if local_storage_enabled column exists
        cursor.execute("PRAGMA table_info(system_config)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'local_storage_enabled' not in columns:
            print("Adding local_storage_enabled column to system_config...")
            cursor.execute("""
                ALTER TABLE system_config 
                ADD COLUMN local_storage_enabled BOOLEAN DEFAULT 1
            """)
            print("✅ local_storage_enabled column added (default: enabled)")
        else:
            print("ℹ️ local_storage_enabled column already exists")
        
        if 'local_storage_path' not in columns:
            print("Adding local_storage_path column to system_config...")
            cursor.execute("""
                ALTER TABLE system_config 
                ADD COLUMN local_storage_path TEXT DEFAULT 'pdfs'
            """)
            print("✅ local_storage_path column added (default: 'pdfs')")
        else:
            print("ℹ️ local_storage_path column already exists")
        
        conn.commit()
        print("\n✅ Migration successful!")
        print("\nLocal Storage Configuration:")
        print("  - local_storage_enabled column added/verified")
        print("  - local_storage_path column added/verified")
        print("  - Default: Local storage enabled, path='pdfs'")
        print("\nStorage Options:")
        print("  1. Local only: Enable local storage, disable S3")
        print("  2. S3 only: Disable local storage, enable S3")
        print("  3. Dual storage: Enable both (recommended)")
        print("  4. No storage: Disable both (not recommended)")
    
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
