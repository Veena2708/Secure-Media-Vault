import streamlit as st
import os
from datetime import datetime
from database import (
    create_tables, cursor, conn, 
    log_activity, check_duplicate, get_activity_logs, 
    create_folder, get_folders,
    create_user_profile, get_user_profile, update_user_profile,
    update_storage_stats, get_storage_stats, get_user_profile_with_stats,
    log_login_session, get_login_sessions,
    search_files, get_file_statistics
)
from auth import signup, login, verify_password
from crypto_utils import (
    generate_key, encrypt_file, decrypt_file, generate_hash, 
    compress_data, decompress_data, encrypt_file_compressed, decrypt_file_compressed
)
from file_handler import save_encrypted_file, get_file_size, delete_encrypted_file

# =============== PAGE CONFIG ===============
st.set_page_config(
    page_title="Secure Media Vault",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============== INIT ===============
create_tables()

# =============== GLOBAL STYLING ===============
st.markdown("""
<style>
:root {
    --primary-color: #0066cc;
    --secondary-color: #1a2a4a;
    --success-color: #00cc66;
    --danger-color: #ff3333;
    --border-color: #4da6ff;
}

* {
    margin: 0;
    padding: 0;
}

.main-container {
    max-width: 1200px;
    margin: 0 auto;
}

.header {
    background: linear-gradient(135deg, #0066cc 0%, #1a2a4a 100%);
    padding: 30px;
    border-radius: 10px;
    color: white;
    margin-bottom: 30px;
}

.header h1 {
    font-size: 40px !important;
    margin-bottom: 10px;
}

.stat-card {
    background-color: #1a2a4a;
    padding: 20px;
    border-radius: 10px;
    border-left: 4px solid #4da6ff;
    color: white;
    text-align: center;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}

.stat-value {
    font-size: 32px !important;
    font-weight: bold;
    color: #4da6ff;
    margin: 10px 0;
}

.file-card {
    background-color: #1a2a4a;
    padding: 15px;
    border-radius: 10px;
    border-left: 4px solid #4da6ff;
    color: white;
    margin-bottom: 15px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}

.activity-card {
    background-color: #1a2a4a;
    padding: 15px;
    border-radius: 10px;
    border-left: 4px solid #4da6ff;
    color: white;
    margin-bottom: 15px;
}

.btn-primary {
    background-color: #0066cc;
    color: white;
    padding: 10px 20px;
    border-radius: 5px;
    border: none;
    cursor: pointer;
}

.btn-danger {
    background-color: #ff3333;
    color: white;
    padding: 10px 20px;
    border-radius: 5px;
    border: none;
    cursor: pointer;
}

.welcome-box {
    background: linear-gradient(135deg, #0066cc 0%, #004d99 100%);
    padding: 30px;
    border-radius: 10px;
    color: white;
    margin-bottom: 30px;
}

.progress-bar {
    background-color: #333;
    border-radius: 10px;
    height: 10px;
    margin: 10px 0;
    overflow: hidden;
}

.progress-fill {
    background: linear-gradient(90deg, #0066cc, #4da6ff);
    height: 100%;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# =============== SESSION STATE ===============
if "user" not in st.session_state:
    st.session_state.user = None
if "password" not in st.session_state:
    st.session_state.password = None
if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = None  # None, "login", or "signup"

# =============== AUTH PAGES ===============
def page_login():
    st.markdown("""
    <div class="header">
        <h1>🔐 Secure Media Vault</h1>
        <p style="font-size: 16px; opacity: 0.9;">Your encrypted media storage solution</p>
    </div>
    """, unsafe_allow_html=True)
    
    # If no auth mode selected, show the choice
    if st.session_state.auth_mode is None:
        st.markdown("<h3>Welcome to Secure Media Vault</h3>", unsafe_allow_html=True)
        st.write("Do you have an account?")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            pass
        with col2:
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Yes, I have", type="primary", use_container_width=True):
                    st.session_state.auth_mode = "login"
                    st.rerun()
            with col_b:
                if st.button("No, Create", type="secondary", use_container_width=True):
                    st.session_state.auth_mode = "signup"
                    st.rerun()
    
    # Login mode
    elif st.session_state.auth_mode == "login":
        st.markdown("<h3>Sign In to Your Account</h3>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Sign In", type="primary", use_container_width=True):
                    if login(username, password):
                        st.session_state.user = username
                        st.session_state.password = password
                        create_user_profile(username)
                        log_login_session(username)
                        st.session_state.auth_mode = None
                        st.success("✅ Logged in successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid credentials")
            
            with col_b:
                if st.button("Back", use_container_width=True):
                    st.session_state.auth_mode = None
                    st.rerun()
    
    # Signup mode
    elif st.session_state.auth_mode == "signup":
        st.markdown("<h3>Create Your Account</h3>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.write("Fill in the details below to create your account")
            signup_user = st.text_input("Choose Username")
            signup_pass = st.text_input("Create Password", type="password")
            signup_pass2 = st.text_input("Confirm Password", type="password")
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Create Account", type="primary", use_container_width=True):
                    if not signup_user or not signup_pass:
                        st.error("❌ Please fill all fields")
                    elif signup_pass != signup_pass2:
                        st.error("❌ Passwords don't match")
                    elif len(signup_pass) < 6:
                        st.error("❌ Password must be at least 6 characters")
                    else:
                        if signup(signup_user, signup_pass):
                            st.success("✅ Account created! Please sign in")
                            st.session_state.auth_mode = "login"
                            st.rerun()
                        else:
                            st.error("❌ Username already exists")
            
            with col_b:
                if st.button("Back", use_container_width=True):
                    st.session_state.auth_mode = None
                    st.rerun()

def page_dashboard():
    # Get user stats
    profile, stats = get_user_profile_with_stats(st.session_state.user)
    
    st.markdown(f"""
    <div class="welcome-box">
        <h2>Welcome back, {st.session_state.user}! 👋</h2>
        <p>Your vault is secure and ready</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div>📁 Files</div>
            <div class="stat-value">{stats[1] if stats else 0}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        usage_mb = stats[2] if stats else 0
        storage_limit = profile[2] if profile else 5000
        st.markdown(f"""
        <div class="stat-card">
            <div>💾 Storage</div>
            <div class="stat-value">{usage_mb:.1f} MB</div>
            <small>of {storage_limit:.0f} MB</small>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div>🔒 Encrypted</div>
            <div class="stat-value">100%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        activities = get_activity_logs(st.session_state.user)
        st.markdown(f"""
        <div class="stat-card">
            <div>📊 Activities</div>
            <div class="stat-value">{len(activities)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Storage Progress
    profile, stats = get_user_profile_with_stats(st.session_state.user)
    usage_mb = stats[2] if stats else 0
    storage_limit = profile[2] if profile else 5000
    usage_percent = (usage_mb / storage_limit * 100)
    
    st.markdown("#### Storage Usage")
    col1, col2 = st.columns([3, 1]   )
    with col1:
        st.progress(min(usage_percent / 100, 1.0), text=f"{usage_percent:.1f}%")
    with col2:
        st.markdown(f"**{usage_mb:.1f} / {storage_limit:.0f} MB**")
    
    # Recent Files
    st.markdown("---")
    st.markdown("#### Recent Uploads")
    cursor.execute("SELECT * FROM files WHERE user=? ORDER BY timestamp DESC LIMIT 5", (st.session_state.user,))
    recent_files = cursor.fetchall()
    
    if recent_files:
        for file in recent_files:
            file_id, _, name, path, file_hash, timestamp, folder, compressed = file
            file_size = get_file_size(path)
            st.markdown(f"""
            <div class="file-card">
                <b>📄 {name}</b> • {file_size:.1f} KB • {timestamp}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No files uploaded yet")

def page_upload():
    st.markdown("<h2>📤 Upload Media</h2>", unsafe_allow_html=True)
    st.info("Files will be encrypted with AES-256 before storage")
    
    uploaded_files = st.file_uploader(
        "Select images or videos to upload",
        accept_multiple_files=True,
        type=["jpg", "jpeg", "png", "gif", "mp4", "mov", "avi"]
    )
    
    if uploaded_files and st.button("Encrypt & Upload", type="primary", use_container_width=True):
        key = generate_key(st.session_state.password)
        uploaded_count = 0
        duplicate_count = 0
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        with st.spinner("Encrypting and uploading files..."):
            for idx, file in enumerate(uploaded_files):
                progress = (idx + 1) / len(uploaded_files)
                progress_bar.progress(progress)
                status_text.text(f"Processing: {file.name}")
                
                # Read file
                data = file.read()
                
                # Generate hash  
                file_hash = generate_hash(data)
                
                # Check deduplication
                duplicate = check_duplicate(st.session_state.user, file_hash)
                if duplicate:
                    duplicate_count += 1
                    continue
                
                # Compress
                compressed_data = compress_data(data)
                
                # Encrypt
                encrypted = encrypt_file(compressed_data, key)
                
                # Save
                file_id, path = save_encrypted_file(
                    st.session_state.user, encrypted, folder="root"
                )
                
                # Timestamp
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Insert to DB
                cursor.execute(
                    "INSERT INTO files VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (file_id, st.session_state.user, file.name, path, file_hash, timestamp, "root", 1)
                )
                conn.commit()
                
                # Log activity
                log_activity(st.session_state.user, "UPLOAD", file.name, file_id)
                uploaded_count += 1
        
        # Update storage stats
        update_storage_stats(st.session_state.user)
        
        st.success(f"✅ Uploaded {uploaded_count} file(s)!" + (f" ({duplicate_count} duplicates skipped)" if duplicate_count > 0 else ""))

def page_my_files():
    st.markdown("<h2>📂 My Files</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input("🔍 Search files by name")
    
    with col2:
        sort_by = st.selectbox("Sort by", ["Latest", "Name", "Size"])
    
    # Get files
    if search_query:
        files = search_files(st.session_state.user, search_query)
    else:
        cursor.execute("SELECT * FROM files WHERE user=? ORDER BY timestamp DESC", (st.session_state.user,))
        files = cursor.fetchall()
    
    if files:
        for file in files:
            file_id, _, name, path, file_hash, timestamp, folder, compressed = file
            file_size = get_file_size(path)
            file_type = name.split('.')[-1].upper()
            
            st.markdown(f"""
            <div class="file-card">
            <b>ID:</b> {file_id} | <b>File:</b> {name} | <b>Size:</b> {file_size:.2f} KB | <b>Type:</b> {file_type} | <b>Uploaded:</b> {timestamp}
            </div>
            """, unsafe_allow_html=True)
            
            # Preview
            key = generate_key(st.session_state.password)
            try:
                with open(path, "rb") as f:
                    encrypted_data = f.read()
                preview_data = decrypt_file_compressed(encrypted_data, key)
                
                col1, col2 = st.columns([1, 3])
                with col1:
                    if name.lower().endswith(("png", "jpg", "jpeg", "gif")):
                        st.image(preview_data, width=200)
                
                with col2:
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button(f"Decrypt & Download", key=f"dec_{file_id}"):
                            decrypted = decrypt_file_compressed(encrypted_data, key)
                            new_hash = generate_hash(decrypted)
                            
                            if new_hash == file_hash:
                                log_activity(st.session_state.user, "DECRYPT", name, file_id)
                                st.download_button(
                                    label="Download",
                                    data=decrypted,
                                    file_name=name,
                                    key=f"down_{file_id}"
                                )
                            else:
                                st.error("❌ File integrity check failed!")
                    
                    with col_b:
                        if st.button(f"Delete", key=f"del_{file_id}", type="secondary"):
                            delete_encrypted_file(path)
                            cursor.execute("DELETE FROM files WHERE id=?", (file_id,))
                            conn.commit()
                            log_activity(st.session_state.user, "DELETE", name, file_id)
                            update_storage_stats(st.session_state.user)
                            st.success("✅ File deleted")
                            st.rerun()
            except:
                st.warning("Preview not available")
            
            st.divider()
    else:
        st.info("No files found. Start by uploading some files!")

def page_activity():
    st.markdown("<h2>📋 Activity History</h2>", unsafe_allow_html=True)
    
    activities = get_activity_logs(st.session_state.user)
    
    if activities:
        for activity in activities:
            activity_id, user, action, file_name, file_id, timestamp = activity
            
            action_icon = {
                "UPLOAD": "📤",
                "DECRYPT": "🔓",
                "DELETE": "🗑️"
            }.get(action, "📌")
            
            color = {
                "UPLOAD": "#00cc66",
                "DECRYPT": "#4da6ff",
                "DELETE": "#ff3333"
            }.get(action, "#ffffff")
            
            st.markdown(f"""
            <div class="activity-card">
            <b>{action_icon} {action}</b> - {file_name} (ID: {file_id})<br>
            <small>{timestamp}</small>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No activity yet")

def page_profile():
    st.markdown("<h2>👤 Profile & Settings</h2>", unsafe_allow_html=True)
    
    profile, stats = get_user_profile_with_stats(st.session_state.user)
    
    tab1, tab2, tab3 = st.tabs(["Account", "Security", "Preferences"])
    
    with tab1:
        st.markdown("#### Account Information")
        st.write(f"**Username:** {st.session_state.user}")
        
        display_name = st.text_input("Display Name", value=profile[1] if profile else "")
        if st.button("Save Display Name"):
            update_user_profile(st.session_state.user, display_name=display_name)
            st.success("✅ Profile updated")
    
    with tab2:
        st.markdown("#### Security Settings")
        
        st.subheader("Change Password")
        old_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        
        if st.button("Change Password", type="primary"):
            if old_password != st.session_state.password:
                st.error("❌ Current password is incorrect")
            elif len(new_password) < 6:
                st.error("❌ Password must be at least 6 characters")
            elif new_password != confirm_password:
                st.error("❌ Passwords don't match")
            else:
                # Update password in DB
                from auth import hash_password
                cursor.execute("UPDATE users SET password=? WHERE username=?", (hash_password(new_password), st.session_state.user))
                conn.commit()
                st.success("✅ Password changed successfully")
        
        st.subheader("Login Sessions")
        sessions = get_login_sessions(st.session_state.user, limit=5)
        for session in sessions:
            session_id, user, login_time, ip, device = session
            st.markdown(f"• {device} - {ip} - {login_time}")
    
    with tab3:
        st.markdown("#### Preferences")
        
        theme = st.selectbox("Theme", ["Dark", "Light"], index=0)
        current_limit = int(profile[2] if profile and profile[2] else 5000)
        storage_limit = st.slider("Storage Limit (MB)", 100, 50000, value=current_limit)
        
        if st.button("Save Preferences"):
            update_user_profile(st.session_state.user, theme=theme.lower())
            cursor.execute("UPDATE user_profiles SET storage_limit_mb=? WHERE user=?", (storage_limit, st.session_state.user))
            conn.commit()
            st.success("✅ Settings saved")

def page_help():
    st.markdown("<h2>❓ Help & FAQ</h2>", unsafe_allow_html=True)
    
    st.markdown("""
    ### Getting Started
    1. Create an account with a strong password
    2. Upload your media files
    3. Files are automatically encrypted with AES-256
    4. Download and decrypt anytime
    
    ### Features
    - **End-to-End Encryption** - Only you can decrypt your files
    - **Compression** - Files are compressed before encryption to save space
    - **Deduplication** - Duplicate files are detected and not stored twice
    - **Activity Logging** - Track all uploads, downloads, and deletions
    - **Secure Storage** - Files stored in encrypted format (.enc)
    
    ### Tips
    - Use a strong password (8+ characters, mix of letters, numbers, symbols)
    - Keep your password safe - we can't recover it
    - Regularly download important files as backups
    - Check activity logs to monitor your vault
    
    ### Security
    - Passwords are hashed with SHA-256
    - Files are encrypted with Fernet (AES-256)
    - All communications are local (no external servers)
    """)

# =============== MAIN APP ===============
if not st.session_state.user:
    page_login()
else:
    # Sidebar
    with st.sidebar:
        st.markdown(f"**👤 {st.session_state.user}**")
        st.divider()
        
        page = st.selectbox(
            "Navigate",
            ["Dashboard", "Upload", "My Files", "Activity", "Profile", "Help"]
        )
        
        st.divider()
        if st.button("Logout", type="secondary", use_container_width=True):
            st.session_state.user = None
            st.session_state.password = None
            st.rerun()
    
    # Pages
    if page == "Dashboard":
        page_dashboard()
    elif page == "Upload":
        page_upload()
    elif page == "My Files":
        page_my_files()
    elif page == "Activity":
        page_activity()
    elif page == "Profile":
        page_profile()
    elif page == "Help":
        page_help()
