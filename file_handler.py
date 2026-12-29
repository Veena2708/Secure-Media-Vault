"""Store new encrypted files with safe, non-user-controlled path components."""
import hashlib
from pathlib import Path
import uuid

def save_encrypted_file(user, encrypted_data, folder="root"):
    user_id = hashlib.sha256(user.encode()).hexdigest()
    folder_id = hashlib.sha256(folder.encode()).hexdigest()
    directory = Path("vault") / user_id / folder_id
    directory.mkdir(parents=True, exist_ok=True)
    file_id = uuid.uuid4().hex
    path = directory / f"{file_id}.enc"
    with path.open("xb") as file:
        file.write(encrypted_data)
    return file_id, str(path)

def get_file_size(path):
    path = Path(path)
    return path.stat().st_size / 1024 if path.exists() else 0

def delete_encrypted_file(path):
    path = Path(path)
    if path.exists():
        path.unlink()
        return True
    return False
