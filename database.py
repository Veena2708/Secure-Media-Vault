import sqlite3

def connect_db():
    conn = sqlite3.connect("vault.db", check_same_thread=False)
    return conn

conn = connect_db()
cursor = conn.cursor()

def create_tables():
    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # User profiles table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_profiles (
        user TEXT PRIMARY KEY,
        display_name TEXT,
        storage_limit_mb REAL DEFAULT 5000,
        theme TEXT DEFAULT 'dark',
        two_factor_enabled INTEGER DEFAULT 0
    )
    """)

    # Files table (with timestamp, folder support, deduplication)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS files (
        id TEXT PRIMARY KEY,
        user TEXT,
        original_name TEXT,
        path TEXT,
        hash TEXT,
        timestamp TEXT,
        folder TEXT DEFAULT 'root',
        compressed INTEGER DEFAULT 0
    )
    """)

    # Folders table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS folders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        folder_name TEXT,
        parent_folder TEXT DEFAULT 'root',
        created_at TEXT
    )
    """)

    # Activity logs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS activity_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        action TEXT,
        file_name TEXT,
        file_id TEXT,
        timestamp TEXT
    )
    """)

    # Login sessions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS login_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        login_time TEXT,
        ip_address TEXT,
        device_info TEXT
    )
    """)

    # Storage stats table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS storage_stats (
        user TEXT PRIMARY KEY,
        total_files INTEGER DEFAULT 0,
        total_size_mb REAL DEFAULT 0,
        last_updated TEXT
    )
    """)

    conn.commit()

# Activity Logging Functions
def log_activity(user, action, file_name, file_id=""):
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO activity_logs (user, action, file_name, file_id, timestamp) VALUES (?, ?, ?, ?, ?)",
        (user, action, file_name, file_id, timestamp)
    )
    conn.commit()

def get_activity_logs(user):
    cursor.execute("SELECT * FROM activity_logs WHERE user=? ORDER BY timestamp DESC", (user,))
    return cursor.fetchall()

# Deduplication Functions
def check_duplicate(user, file_hash):
    cursor.execute("SELECT * FROM files WHERE user=? AND hash=?", (user, file_hash))
    return cursor.fetchone()

# Folder Functions
def create_folder(user, folder_name, parent="root"):
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO folders (user, folder_name, parent_folder, created_at) VALUES (?, ?, ?, ?)",
        (user, folder_name, parent, timestamp)
    )
    conn.commit()

def get_folders(user):
    cursor.execute("SELECT * FROM folders WHERE user=?", (user,))
    return cursor.fetchall()

# User Profile Functions
def create_user_profile(user, display_name=""):
    cursor.execute(
        "INSERT OR IGNORE INTO user_profiles (user, display_name) VALUES (?, ?)",
        (user, display_name or user)
    )
    conn.commit()

def get_user_profile(user):
    cursor.execute("SELECT * FROM user_profiles WHERE user=?", (user,))
    return cursor.fetchone()

def update_user_profile(user, display_name=None, theme=None):
    if display_name:
        cursor.execute("UPDATE user_profiles SET display_name=? WHERE user=?", (display_name, user))
    if theme:
        cursor.execute("UPDATE user_profiles SET theme=? WHERE user=?", (theme, user))
    conn.commit()

# Storage Stats Functions
def update_storage_stats(user):
    from datetime import datetime
    cursor.execute("SELECT COUNT(*), SUM(CAST(COALESCE((SELECT COUNT(*) FROM files WHERE user=?), 0) AS REAL)) FROM files WHERE user=?", (user, user))
    cursor.execute("SELECT COUNT(*) FROM files WHERE user=?", (user,))
    file_count = cursor.fetchone()[0]
    
    # Calculate total size
    cursor.execute("SELECT path FROM files WHERE user=?", (user,))
    files = cursor.fetchall()
    total_size = 0
    import os
    for file_path in files:
        if os.path.exists(file_path[0]):
            total_size += os.path.getsize(file_path[0])
    
    total_size_mb = total_size / (1024 * 1024)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute(
        "INSERT OR REPLACE INTO storage_stats (user, total_files, total_size_mb, last_updated) VALUES (?, ?, ?, ?)",
        (user, file_count, total_size_mb, timestamp)
    )
    conn.commit()

def get_storage_stats(user):
    cursor.execute("SELECT * FROM storage_stats WHERE user=?", (user,))
    return cursor.fetchone()

def get_user_profile_with_stats(user):
    profile = get_user_profile(user)
    stats = get_storage_stats(user)
    return profile, stats

# Session Functions
def log_login_session(user, ip="local", device="web"):
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO login_sessions (user, login_time, ip_address, device_info) VALUES (?, ?, ?, ?)",
        (user, timestamp, ip, device)
    )
    conn.commit()

def get_login_sessions(user, limit=10):
    cursor.execute(
        "SELECT * FROM login_sessions WHERE user=? ORDER BY login_time DESC LIMIT ?",
        (user, limit)
    )
    return cursor.fetchall()

# Search & Filter
def search_files(user, query, folder="root"):
    cursor.execute(
        "SELECT * FROM files WHERE user=? AND folder=? AND original_name LIKE ? ORDER BY timestamp DESC",
        (user, folder, f"%{query}%")
    )
    return cursor.fetchall()

def get_file_statistics(user):
    """Get statistics about user's files"""
    cursor.execute("SELECT * FROM storage_stats WHERE user=?", (user,))
    return cursor.fetchone()