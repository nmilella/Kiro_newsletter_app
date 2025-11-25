"""
Script to clean up duplicate API sources in the database.
Keeps the first enabled NewsAPI.org entry and removes duplicates.
"""
import sqlite3

def cleanup_duplicate_sources():
    conn = sqlite3.connect('data/newsletter.db')
    cursor = conn.cursor()
    
    # Show current state
    print("Current API sources:")
    cursor.execute("SELECT id, name, api_url, enabled FROM news_api_sources ORDER BY id")
    for row in cursor.fetchall():
        status = "Enabled" if row[3] else "Disabled"
        print(f"  ID {row[0]}: {row[1]} - {status}")
    
    print("\n" + "="*60)
    
    # Delete duplicate NewsAPI.org entries (keep ID 1, remove 2 and 3)
    cursor.execute("DELETE FROM news_api_sources WHERE id IN (2, 3)")
    deleted_count = cursor.rowcount
    
    conn.commit()
    
    print(f"\nDeleted {deleted_count} duplicate entries")
    print("\nUpdated API sources:")
    
    # Show updated state
    cursor.execute("SELECT id, name, api_url, enabled FROM news_api_sources ORDER BY id")
    for row in cursor.fetchall():
        status = "Enabled" if row[3] else "Disabled"
        print(f"  ID {row[0]}: {row[1]} - {status}")
    
    conn.close()
    print("\n✅ Cleanup complete!")

if __name__ == "__main__":
    cleanup_duplicate_sources()
