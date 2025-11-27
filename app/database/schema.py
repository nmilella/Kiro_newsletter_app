"""
Database schema definitions for the Weekly Newsletter System.
"""

# SQL statements for creating all required tables
CREATE_MACRO_ARGUMENTS_TABLE = """
CREATE TABLE IF NOT EXISTS macro_arguments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    argument TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_NEWS_API_SOURCES_TABLE = """
CREATE TABLE IF NOT EXISTS news_api_sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    api_url TEXT NOT NULL,
    api_key TEXT,
    enabled BOOLEAN DEFAULT 1,
    is_custom BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_MAILING_LIST_TABLE = """
CREATE TABLE IF NOT EXISTS mailing_list (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_SMTP_CONFIG_TABLE = """
CREATE TABLE IF NOT EXISTS smtp_config (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    host TEXT NOT NULL,
    port INTEGER NOT NULL,
    username TEXT NOT NULL,
    password_encrypted TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_SYSTEM_CONFIG_TABLE = """
CREATE TABLE IF NOT EXISTS system_config (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    auto_email_enabled BOOLEAN DEFAULT 1,
    schedule_enabled BOOLEAN DEFAULT 0,
    schedule_day_of_week INTEGER,
    schedule_hour INTEGER,
    schedule_minute INTEGER,
    max_articles_per_newsletter INTEGER DEFAULT 5,
    s3_upload_enabled BOOLEAN DEFAULT 0,
    local_storage_enabled BOOLEAN DEFAULT 1,
    local_storage_path TEXT DEFAULT 'pdfs',
    encryption_key TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_S3_CONFIG_TABLE = """
CREATE TABLE IF NOT EXISTS s3_config (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    aws_access_key_id TEXT,
    aws_secret_access_key TEXT,
    aws_region TEXT DEFAULT 'eu-south-1',
    s3_bucket_name TEXT,
    s3_path_prefix TEXT DEFAULT 'newsletters/',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_GENERATION_HISTORY_TABLE = """
CREATE TABLE IF NOT EXISTS generation_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pdf_filename TEXT NOT NULL,
    article_count INTEGER,
    email_sent BOOLEAN,
    email_count INTEGER,
    status TEXT,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# List of all table creation statements
ALL_TABLES = [
    CREATE_MACRO_ARGUMENTS_TABLE,
    CREATE_NEWS_API_SOURCES_TABLE,
    CREATE_MAILING_LIST_TABLE,
    CREATE_SMTP_CONFIG_TABLE,
    CREATE_SYSTEM_CONFIG_TABLE,
    CREATE_S3_CONFIG_TABLE,
    CREATE_GENERATION_HISTORY_TABLE,
]
