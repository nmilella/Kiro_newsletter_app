"""
Script to reset S3 configuration in the database.
Run this if you get "failed to decrypt S3 configuration" error.
"""

import sqlite3
import os
from pathlib import Path

# Get database path
db_path = os.getenv('DATABASE_PATH', 'data/newsletter.db')

print(f"🔧 Resetting S3 configuration in: {db_path}")

# Connect to database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Delete S3 configuration
    cursor.execute("DELETE FROM s3_config WHERE id = 1")
    conn.commit()
    
    rows_deleted = cursor.rowcount
    
    if rows_deleted > 0:
        print(f"✅ S3 configuration deleted successfully ({rows_deleted} row)")
        print("ℹ️  You can now reconfigure S3 in the web interface")
    else:
        print("ℹ️  No S3 configuration found (already clean)")
    
except sqlite3.Error as e:
    print(f"❌ Database error: {e}")
    conn.rollback()
finally:
    conn.close()

print("\n📋 Next steps:")
print("1. Restart the application: docker-compose restart")
print("2. Go to S3 Settings page")
print("3. Enter your AWS credentials again")
print("4. Click 'Save Configuration'")
