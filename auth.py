"""Password verification with backward-compatible login upgrades."""
import hashlib
import hmac
import os
import re
import sqlite3
from contextlib import closing
from database import connect_db

ITERATIONS = 600_000

def valid_username(username):
    return bool(re.fullmatch(r"[A-Za-z0-9_.-]{3,64}", username)) and username not in (".", "..")

def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"

def verify_password(password, hashed):
    if not isinstance(hashed, str):
        return False
    if re.fullmatch(r"[a-f0-9]{64}", hashed):
        return hmac.compare_digest(hashlib.sha256(password.encode()).hexdigest(), hashed)
    try:
        algorithm, iterations, salt, digest = hashed.split("$")
        rounds = int(iterations)
        if algorithm != "pbkdf2_sha256" or not 600_000 <= rounds <= 2_000_000:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), rounds)
        return hmac.compare_digest(actual.hex(), digest)
    except (ValueError, TypeError):
        return False

def signup(username, password):
    if not valid_username(username) or len(password) < 12:
        return False
    try:
        with closing(connect_db()) as conn, conn:
            conn.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                         (username, hash_password(password)))
        return True
    except sqlite3.IntegrityError:
        return False

def login(username, password):
    with closing(connect_db()) as conn, conn:
        row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if not row or not verify_password(password, row[2]):
            return None
        if re.fullmatch(r"[a-f0-9]{64}", row[2]):
            # Upgrade the login hash, not the file encryption password.
            conn.execute("UPDATE users SET password=? WHERE id=? AND password=?",
                         (hash_password(password), row[0], row[2]))
        return row

def change_password_if_empty(username, old_password, new_password):
    if len(new_password) < 12:
        return "invalid"
    with closing(connect_db()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if not row or not verify_password(old_password, row[2]):
            return "invalid"
        if conn.execute("SELECT 1 FROM files WHERE user=? LIMIT 1", (username,)).fetchone():
            return "files_exist"
        conn.execute("UPDATE users SET password=? WHERE id=?", (hash_password(new_password), row[0]))
        return "changed"
