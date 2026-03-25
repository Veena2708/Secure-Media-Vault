import streamlit as st
import os
from datetime import datetime
from database import create_tables, cursor, conn, log_activity, check_duplicate, get_activity_logs, create_folder, get_folders
from auth import signup, login
from crypto_utils import generate_key, encrypt_file, decrypt_file, generate_hash, compress_data, decompress_data, encrypt_file_compressed, decrypt_file_compressed
from file_handler import save_encrypted_file, get_file_size, delete_encrypted_file

# ---------------- INIT ----------------
create_tables()

st.title("Secure Media Vault")

st.markdown("""
<style>
.big-title {
    font-size:30px !important;
    font-weight:bold;
}
.card {
    padding: 10px;
    border-radius: 10px;
    background-color: #f5f5f5;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION ----------------
if "user" not in st.session_state:
    st.session_state.user = None

# ---------------- MENU ----------------
menu = st.sidebar.selectbox("Menu", ["Login", "Signup"])

# ---------------- SIGNUP ----------------
if menu == "Signup":
    st.subheader("Create Account")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Signup"):
        if signup(user, pwd):
            st.success("Account created!")
        else:
            st.error("User already exists")

# ---------------- LOGIN ----------------
elif menu == "Login":
    st.subheader("Login")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if login(user, pwd):
            st.session_state.user = user
            st.session_state.password = pwd
            st.success("Logged in!")
        else:
            st.error("Invalid credentials")

# ---------------- DASHBOARD ----------------
if st.session_state.user:
    st.sidebar.success(f"Logged in as {st.session_state.user}")

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()

    menu2 = st.sidebar.selectbox("Options", ["Upload", "My Files", "Activity Logs"])

    # ---------------- UPLOAD ----------------
    if menu2 == "Upload":
        st.subheader("Upload Media")
        st.info("Files will be encrypted before storage.")

        uploaded_files = st.file_uploader(
            "Upload Images/Videos",
            accept_multiple_files=True
        )

        if uploaded_files and st.button("Encrypt & Store"):
            key = generate_key(st.session_state.password)

            with st.spinner("Encrypting files..."):
                uploaded_count = 0
                duplicate_count = 0
                
                for file in uploaded_files:
                    # 1. Read file
                    data = file.read()

                    # 2. Generate hash
                    file_hash = generate_hash(data)
                    
                    # 3. CHECK DEDUPLICATION
                    duplicate = check_duplicate(st.session_state.user, file_hash)
                    if duplicate:
                        st.warning(f"⚠️ {file.name} already exists in vault (using original)")
                        duplicate_count += 1
                        continue

                    # 4. COMPRESS data before encryption
                    compressed_data = compress_data(data)
                    
                    # 5. Encrypt compressed data
                    encrypted = encrypt_file(compressed_data, key)

                    # 6. Save encrypted file
                    file_id, path = save_encrypted_file(
                        st.session_state.user, encrypted, folder="root"
                    )

                    # 7. Timestamp
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    # 8. INSERT INTO DB (with compression flag)
                    cursor.execute(
                        "INSERT INTO files VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (file_id, st.session_state.user, file.name, path, file_hash, timestamp, "root", 1)
                    )
                    conn.commit()
                    
                    # LOG ACTIVITY
                    log_activity(st.session_state.user, "UPLOAD", file.name, file_id)
                    uploaded_count += 1

            st.success(f"✅ Uploaded {uploaded_count} file(s)!" + (f" ({duplicate_count} duplicates skipped)" if duplicate_count > 0 else ""))

    # ---------------- MY FILES ----------------
    elif menu2 == "My Files":
        st.markdown('<p class="big-title">Your Vault</p>', unsafe_allow_html=True)

        cursor.execute("SELECT * FROM files WHERE user=?", (st.session_state.user,))
        files = cursor.fetchall()

        search = st.text_input("🔍 Search file")
        if search:
            files = [f for f in files if search.lower() in f[2].lower()]

        for file in files:
            file_id, _, name, path, file_hash, timestamp, folder, compressed = file

            # File metadata
            file_size = get_file_size(path)
            file_type = name.split('.')[-1]

            st.markdown(f"""
            <div style="background-color: #1a2a4a; padding: 15px; border-radius: 10px; margin-bottom: 15px; border-left: 4px solid #4da6ff; color: #ffffff;">
            <b>ID:</b> {file_id} <br>
            <b>File:</b> {name} <br>
            <b>Size:</b> {file_size:.2f} KB <br>
            <b>Type:</b> {file_type.upper()} <br>
            <b>Uploaded:</b> {timestamp}
            </div>
            """, unsafe_allow_html=True)

            # Preview (decrypt and decompress first)
            key = generate_key(st.session_state.password)
            try:
                with open(path, "rb") as f:
                    encrypted_data = f.read()

                # Decompress after decryption
                preview_data = decrypt_file_compressed(encrypted_data, key)

                if name.lower().endswith(("png", "jpg", "jpeg")):
                    st.image(preview_data, width=200)
                elif name.lower().endswith(("mp4", "mov")):
                    st.video(preview_data)
            except:
                st.warning("Preview not available")

            col1, col2 = st.columns(2)

            # DECRYPT
            with col1:
                if st.button(f"Decrypt & Download {file_id}", key=f"dec_{file_id}"):
                    with open(path, "rb") as f:
                        encrypted_data = f.read()

                    # Decompress after decryption
                    decrypted = decrypt_file_compressed(encrypted_data, key)
                    new_hash = generate_hash(decrypted)

                    if new_hash != file_hash:
                        st.error("File integrity compromised!")
                    else:
                        st.success("File is safe")
                        # LOG ACTIVITY
                        log_activity(st.session_state.user, "DECRYPT", name, file_id)

                    st.download_button(
                        label="Download",
                        data=decrypted,
                        file_name=name,
                        key=f"down_{file_id}"
                    )

            # DELETE
            with col2:
                if st.button(f"Delete {file_id}", key=f"del_{file_id}"):
                    delete_encrypted_file(path)

                    cursor.execute("DELETE FROM files WHERE id=?", (file_id,))
                    conn.commit()
                    
                    # LOG ACTIVITY
                    log_activity(st.session_state.user, "DELETE", name, file_id)

                    st.warning("File deleted")
                    st.rerun()

    # ✅ ACTIVITY LOGS ----------------
    elif menu2 == "Activity Logs":
        st.markdown('<p class="big-title">Activity History</p>', unsafe_allow_html=True)
        
        activities = get_activity_logs(st.session_state.user)
        
        if activities:
            for activity in activities:
                activity_id, user, action, file_name, file_id, timestamp = activity
                
                action_emoji = {
                    "UPLOAD": "📤",
                    "DECRYPT": "🔓",
                    "DELETE": "🗑️"
                }.get(action, "📌")
                
                st.markdown(f"""
                <div style="background-color: #1a2a4a; padding: 15px; border-radius: 10px; margin-bottom: 15px; border-left: 4px solid #4da6ff; color: #ffffff;">
                <b>{action_emoji} {action}</b> - {file_name} <br>
                <small>{timestamp} | ID: {file_id}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No activity yet")