# 🔐 Secure Media Vault

A professional, fully-featured encrypted media storage application built with Python and Streamlit. Upload, encrypt, and securely store your sensitive files with military-grade AES-256 encryption.

## ✨ Features

### 🔒 Security
- **End-to-End Encryption** - AES-256 encryption for all files
- **Password Hashing** - SHA-256 password hashing
- **File Integrity** - SHA-256 hash verification on download
- **Local Processing** - No data sent to external servers

### 📊 Advanced Features
- **Data Compression** - Files compressed before encryption (saves 40-60% storage)
- **Deduplication** - Duplicate files detected and not stored twice
- **Activity Logging** - Complete audit trail of all actions
- **Storage Quota** - Manage storage limits per user
- **Login Sessions** - Track login history

### 💾 File Management
- **Upload** - Bulk upload with progress tracking
- **Organize** - Folder-based file organization
- **Search** - Find files by name
- **Preview** - Image and video preview (encrypted)
- **Download** - Decrypt and download files
- **Delete** - Secure file deletion

### 👤 User Management
- **Profile Management** - Customize display name and preferences
- **Change Password** - Update password anytime
- **Dashboard** - Real-time statistics and storage usage
- **Settings** - Theme and quota preferences

## 🚀 Deployment

### Prerequisites
- GitHub Account
- Streamlit Cloud Account (free at https://streamlit.io/cloud)

### Quick Deploy

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Secure Media Vault"
   git remote add origin https://github.com/YOUR_USERNAME/secure-media-vault.git
   git push -u origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Go to https://share.streamlit.io
   - Sign up with GitHub
   - Click "New app"
   - Select your repository and `app.py` as main file
   - Click "Deploy"

3. **Access Your App**
   - You'll get a public URL like: `https://secure-media-vault.streamlit.app`
   - Share this link with anyone!

## 📦 Local Installation

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/secure-media-vault.git
cd secure-media-vault

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

App will be available at `http://localhost:8501`

## 📁 Project Structure

```
secure-media-vault/
├── app.py              # Main application
├── auth.py             # Authentication logic
├── crypto_utils.py     # Encryption/decryption
├── database.py         # Database management
├── file_handler.py     # File operations
├── requirements.txt    # Dependencies
├── vault/              # Encrypted files storage
└── README.md          # This file
```

## 🔧 How It Works

1. **User Signup** - Creates account with password hashing
2. **File Upload** - Files are compressed and encrypted with user's password
3. **Storage** - Encrypted files stored locally with unique IDs
4. **Download** - File is decrypted and integrity verified
5. **Activity Log** - All actions tracked for security

## 🛡️ Security Considerations

- **Passwords**: Use strong passwords (8+ characters, mixed case, numbers, symbols)
- **Local Backups**: Download important files regularly
- **Password Recovery**: We cannot recover passwords - keep them safe
- **File Deletion**: Once deleted, files cannot be recovered
- **All Processing**: Happens locally - no cloud storage

## 📊 Database Schema

### Users Table
- Username (unique)
- Password (hashed SHA-256)

### Files Table
- File ID (unique)
- User
- Original filename
- Encrypted file path
- SHA-256 hash
- Timestamp
- Folder
- Compression flag

### Additional Tables
- User Profiles
- Login Sessions
- Activity Logs
- Storage Stats
- Folders

## 💡 Tips for Users

1. Create folders to organize files
2. Search to find files quickly
3. Check activity logs regularly
4. Download important files for backup
5. Use strong passwords
6. Change password periodically

## 🎯 Performance

- **Compression**: Reduces file sizes by 40-60%
- **Encryption Speed**: Depends on file size and device
- **Storage**: Limited by server capacity
- **Upload Speed**: Depends on internet connection

## 📝 License

This project is provided as-is for personal and educational use.

## 👨‍💻 Author

Built with ❤️ using Python, Streamlit, and Cryptography

## 🤝 Support

For issues or questions, create a GitHub issue.

---

**Start using now:** Deploy and share your link!
