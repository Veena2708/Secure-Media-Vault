"""Authenticated media encryption; read legacy vault files without rewriting them."""
import base64
import hashlib
import os
import zlib
from cryptography.fernet import Fernet, InvalidToken

MAGIC = b"SMV1\x00"
SALT_SIZE = 16
ITERATIONS = 600_000

def generate_key(password):
    """Legacy SHA-256-derived Fernet key; retained only for compatibility."""
    return base64.urlsafe_b64encode(hashlib.sha256(password.encode()).digest())

def _derive_key(password, salt):
    return base64.urlsafe_b64encode(
        hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    )

def encrypt_file(file_data, key):
    return Fernet(key).encrypt(file_data)

def decrypt_file(file_data, key):
    return Fernet(key).decrypt(file_data)

def generate_hash(data):
    return hashlib.sha256(data).hexdigest()

def compress_data(data):
    return zlib.compress(data, level=9)

def decompress_data(data):
    return zlib.decompress(data)

def encrypt_file_compressed(file_data, key):
    return encrypt_file(compress_data(file_data), key)

def decrypt_file_compressed(file_data, key):
    return decompress_data(decrypt_file(file_data, key))

def encrypt_media(data, password):
    """Version 1: format marker, 16-byte unique salt and authenticated token."""
    salt = os.urandom(SALT_SIZE)
    return MAGIC + salt + encrypt_file_compressed(data, _derive_key(password, salt))

def decrypt_media(data, password):
    if data.startswith(MAGIC):
        start = len(MAGIC)
        if len(data) <= start + SALT_SIZE:
            raise InvalidToken
        salt = data[start:start + SALT_SIZE]
        token = data[start + SALT_SIZE:]
        return decrypt_file_compressed(token, _derive_key(password, salt))
    return decrypt_file_compressed(data, generate_key(password))
