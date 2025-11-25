"""
Migration script to add max_articles_per_newsletter column to system_config table.
"""
import sqlite3

def migrate_database():
    """Add max_articles_per_newsletter column if it doesn't exist."""
    conn = sqlite3.connect('data/newsletter.db')
    cursor = conn.cursor()
    
    try:
        # Check if column already exists
        cursor.execute("PRAGMA table_info(system_config)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'max_articles_per_newsletter' not in columns:
            print("Adding max_articles_per_newsletter column...")
            cursor.execute("""
                ALTER TABLE system_config 
                ADD COLUMN max_articles_per_newsletter INTEGER DEFAULT 5
            """)
            conn.commit()
            print("✅ Migration successful: max_articles_per_newsletter column added with default value 5")
        else:
            print("ℹ️ Column max_articles_per_newsletter already exists, skipping migration")
    
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
