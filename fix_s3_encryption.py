"""
Complete script to diagnose and fix S3 encryption issues.
"""

import sqlite3
import os
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

# Get database path
db_path = os.getenv('DATABASE_PATH', 'data/newsletter.db')
encryption_key = os.getenv('ENCRYPTION_KEY')

print("🔍 S3 Encryption Diagnostic Tool")
print("=" * 60)

# Check encryption key
if not encryption_key:
    print("❌ ERROR: ENCRYPTION_KEY not found in environment")
    print("   Please set ENCRYPTION_KEY in your .env file")
    exit(1)

print(f"✅ Encryption key found: {encryption_key[:10]}...{encryption_key[-10:]}")
print(f"✅ Database path: {db_path}")

# Check if database exists
if not Path(db_path).exists():
    print(f"❌ ERROR: Database not found at {db_path}")
    exit(1)

print("✅ Database file exists")

# Connect to database
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

try:
    # Check if s3_config table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='s3_config'")
    if not cursor.fetchone():
        print("❌ ERROR: s3_config table does not exist")
        print("   Run database initialization first")
        exit(1)
    
    print("✅ s3_config table exists")
    
    # Check if configuration exists
    cursor.execute("SELECT * FROM s3_config WHERE id = 1")
    row = cursor.fetchone()
    
    if not row:
        print("ℹ️  No S3 configuration found (this is OK)")
        print("   You can configure S3 in the web interface")
        exit(0)
    
    print("✅ S3 configuration found")
    print(f"   - Region: {row['aws_region']}")
    print(f"   - Bucket: {row['s3_bucket_name']}")
    print(f"   - Path Prefix: {row['s3_path_prefix']}")
    print(f"   - Updated: {row['updated_at']}")
    
    # Try to decrypt
    print("\n🔐 Testing decryption...")
    
    cipher = Fernet(encryption_key.encode())
    
    try:
        # Try to decrypt access key
        encrypted_access_key = row['aws_access_key_id_encrypted']
        decrypted_access_key = cipher.decrypt(encrypted_access_key.encode()).decode()
        print(f"✅ Access Key decrypted successfully: {decrypted_access_key[:4]}...{decrypted_access_key[-4:]}")
        
        # Try to decrypt secret key
        encrypted_secret_key = row['aws_secret_access_key_encrypted']
        decrypted_secret_key = cipher.decrypt(encrypted_secret_key.encode()).decode()
        print(f"✅ Secret Key decrypted successfully: {decrypted_secret_key[:4]}...****")
        
        print("\n✅ SUCCESS: All credentials decrypted successfully!")
        print("   Your S3 configuration is valid.")
        
    except InvalidToken:
        print("\n❌ DECRYPTION FAILED: Invalid encryption key")
        print("\n🔧 SOLUTION:")
        print("   The S3 configuration was encrypted with a different key.")
        print("   You have two options:")
        print("\n   Option 1: Reset S3 configuration (RECOMMENDED)")
        print("   - This will delete the current S3 config")
        print("   - You'll need to re-enter your AWS credentials")
        print("\n   Option 2: Restore the old encryption key")
        print("   - Find the old ENCRYPTION_KEY value")
        print("   - Update your .env file with the old key")
        
        # Ask user if they want to reset
        print("\n" + "=" * 60)
        response = input("Do you want to reset S3 configuration now? (yes/no): ").strip().lower()
        
        if response in ['yes', 'y']:
            cursor.execute("DELETE FROM s3_config WHERE id = 1")
            conn.commit()
            print("\n✅ S3 configuration deleted successfully")
            print("\n📋 Next steps:")
            print("1. Restart the application: docker-compose restart")
            print("2. Go to S3 Settings page")
            print("3. Enter your AWS credentials again")
            print("4. Click 'Save Configuration'")
        else:
            print("\n❌ Reset cancelled")
            print("   Please fix the encryption key manually")
    
except sqlite3.Error as e:
    print(f"\n❌ Database error: {e}")
finally:
    conn.close()

print("\n" + "=" * 60)
