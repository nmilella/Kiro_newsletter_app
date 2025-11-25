"""
Seed data for the Weekly Newsletter System.
Populates default API sources if the database is empty.
"""

from app.database.db_manager import get_db_manager


def seed_default_api_sources():
    """
    Seed the database with default news API sources.
    Only adds sources if the news_api_sources table is empty.
    """
    db_manager = get_db_manager()
    
    # Check if table is empty
    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM news_api_sources")
        count = cursor.fetchone()[0]
        
        # Only seed if table is empty
        if count == 0:
            default_sources = [
                {
                    'name': 'NewsAPI.org',
                    'api_url': 'https://newsapi.org/v2/everything',
                    'enabled': 1,
                    'is_custom': 0
                },
                {
                    'name': 'GNews.io',
                    'api_url': 'https://gnews.io/api/v4/search',
                    'enabled': 1,
                    'is_custom': 0
                },
                {
                    'name': 'The Guardian API',
                    'api_url': 'https://content.guardianapis.com/search',
                    'enabled': 1,
                    'is_custom': 0
                },
                {
                    'name': 'ANSA (Italian News)',
                    'api_url': 'https://newsapi.org/v2/everything?sources=ansa',
                    'enabled': 1,
                    'is_custom': 0
                }
            ]
            
            for source in default_sources:
                cursor.execute(
                    """
                    INSERT INTO news_api_sources (name, api_url, enabled, is_custom)
                    VALUES (?, ?, ?, ?)
                    """,
                    (source['name'], source['api_url'], source['enabled'], source['is_custom'])
                )
            
            conn.commit()
            print(f"Seeded {len(default_sources)} default API sources")
        else:
            print(f"API sources table already contains {count} entries, skipping seed")
