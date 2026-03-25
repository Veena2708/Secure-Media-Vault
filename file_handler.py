import os
import uuid

def save_encrypted_file(user, encrypted_data, folder="root"):
    file_id = str(uuid.uuid4())[:8]
    user_folder = f"vault/{user}/{folder}"

    os.makedirs(user_folder, exist_ok=True)

    path = f"{user_folder}/{file_id}.enc"

    with open(path, "wb") as f:
        f.write(encrypted_data)

    return file_id, path

def get_file_size(path):
    """Get file size in KB"""
    if os.path.exists(path):
        return os.path.getsize(path) / 1024
    return 0

def delete_encrypted_file(path):
    """Delete encrypted file"""
    if os.path.exists(path):
        os.remove(path)
        return True
    return False