# Secure Media Vault

A Python and Streamlit portfolio project demonstrating encrypted media storage, account authentication, file operations and database-backed activity tracking.

## Key features

- Account registration and sign-in
- Image and video upload, encrypted storage and authenticated decryption
- Compression before encryption, duplicate detection and SHA-256 file integrity checks
- File search, preview, download and removal
- Activity history, user preferences and storage statistics

## Architecture

```text
Streamlit interface
       |
       +-- Authentication (salted password verification)
       +-- Media pipeline (compress -> derive key -> encrypt)
       +-- SQLite metadata, activity history and statistics
       +-- Local encrypted file storage
```

| Component | Technology |
|---|---|
| Application | Python, Streamlit |
| Database | SQLite |
| Encryption | Fernet, with AES-128-CBC and HMAC-SHA256 |
| Password hashing and new file key derivation | PBKDF2-HMAC-SHA256, unique salts |
| Integrity and deduplication | SHA-256 |
| Compression | zlib |

## Local setup

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Run `pip install -r requirements.txt`.
4. Run `streamlit run app.py`.
5. Create a local account and upload synthetic demonstration media.

The database and encrypted storage directory are created at runtime. Do not commit either to Git.

## Compatibility and safety

New uploads use a versioned encrypted format with a unique random salt per file. Existing files encrypted by the earlier SHA-256 key derivation method can still be decrypted with their original password. Existing legacy account hashes are upgraded on successful login. Existing ciphertext is not migrated automatically.

Password changes are disabled while a user has stored files, because the original password is required for decryption. Back up and verify all media before removing it or undertaking any password migration.

This is an educational local-storage prototype, not an audited production vault or end-to-end encrypted cloud service. In a hosted Streamlit deployment, the application host receives the password and media. Do not use it for real sensitive information. A production system would require independent key management, transaction-safe migration, isolated storage, authentication rate limiting, session revocation, concurrency handling and further security testing.

The historical `app_old.py` is not the supported entry point. Database or media files that were previously committed may remain in Git history even after removal from the current branch.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests use synthetic files and an isolated temporary database; they never access an existing vault.

## Author

Gummidelli Veena Sahithi — Computer Science and Engineering (AI & ML)

[GitHub profile](https://github.com/Veena2708)

AI assistance used for this documentation and proposed security improvements; review and validation remain part of the development process.
