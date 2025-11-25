"""
Script to add Italian news source to existing database.
"""
import sqlite3

def add_italian_news_source():
    conn = sqlite3.connect('data/newsletter.db')
    cursor = conn.cursor()
    
    # Check if ANSA already exists
    cursor.execute("SELECT COUNT(*) FROM news_api_sources WHERE name LIKE '%ANSA%'")
    if cursor.fetchone()[0] > 0:
        print("ANSA news source already exists")
        conn.close()
        return
    
    # Add ANSA Italian news source
    cursor.execute(
        """
        INSERT INTO news_api_sources (name, api_url, enabled, is_custom)
        VALUES (?, ?, ?, ?)
        """,
        ('ANSA (Italian News)', 'https://newsapi.org/v2/everything?sources=ansa', 1, 0)
    )
    
    conn.commit()
    print("Successfully added ANSA (Italian News) source")
    
    # Display all sources
    cursor.execute("SELECT id, name, api_url, enabled FROM news_api_sources")
    print("\nCurrent API sources:")
    for row in cursor.fetchall():
        status = "Enabled" if row[3] else "Disabled"
        print(f"  {row[0]}. {row[1]} - {status}")
    
    conn.close()

if __name__ == "__main__":
    add_italian_news_source()
