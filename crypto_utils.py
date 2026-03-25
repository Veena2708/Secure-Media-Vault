from cryptography.fernet import Fernet
import base64
import hashlib
import zlib

def generate_key(password):
    key = hashlib.sha256(password.encode()).digest()
    return base64.urlsafe_b64encode(key)

def encrypt_file(file_data, key):
    f = Fernet(key)
    return f.encrypt(file_data)

def decrypt_file(file_data, key):
    f = Fernet(key)
    return f.decrypt(file_data)

# Hash generation
def generate_hash(data):
    return hashlib.sha256(data).hexdigest()

# Compression functions
def compress_data(data):
    """Compress data using zlib before encryption"""
    return zlib.compress(data, level=9)

def decompress_data(data):
    """Decompress data after decryption"""
    return zlib.decompress(data)

# Combined encryption with compression
def encrypt_file_compressed(file_data, key):
    """Compress then encrypt data"""
    compressed = compress_data(file_data)
    return encrypt_file(compressed, key)

def decrypt_file_compressed(file_data, key):
    """Decrypt then decompress data"""
    decrypted = decrypt_file(file_data, key)
    return decompress_data(decrypted)