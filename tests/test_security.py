"""Synthetic local tests; never open the real vault database."""
import os
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from cryptography.fernet import InvalidToken

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

class VaultSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original_dir = os.getcwd()
        cls.temp = tempfile.TemporaryDirectory()
        os.chdir(cls.temp.name)
        import database
        import auth
        import crypto_utils
        import file_handler
        cls.db, cls.auth, cls.crypto, cls.files = database, auth, crypto_utils, file_handler
        database.create_tables()

    @classmethod
    def tearDownClass(cls):
        cls.db.conn.close()
        os.chdir(cls.original_dir)
        cls.temp.cleanup()

    def test_new_ciphertext_round_trip_and_tamper(self):
        raw, password = b"synthetic image bytes", "Example-passphrase-1"
        a = self.crypto.encrypt_media(raw, password)
        b = self.crypto.encrypt_media(raw, password)
        self.assertNotEqual(a, b)
        self.assertEqual(self.crypto.decrypt_media(a, password), raw)
        with self.assertRaises(InvalidToken):
            self.crypto.decrypt_media(a, "incorrect passphrase")
        tampered = a[:-8] + b"00000000"
        with self.assertRaises(InvalidToken):
            self.crypto.decrypt_media(tampered, password)

    def test_legacy_ciphertext_is_readable(self):
        raw, password = b"legacy bytes", "old example"
        old = self.crypto.encrypt_file_compressed(raw, self.crypto.generate_key(password))
        self.assertEqual(self.crypto.decrypt_media(old, password), raw)

    def test_salted_hash_and_legacy_login_upgrade(self):
        password = "Example-passphrase-2"
        first, second = self.auth.hash_password(password), self.auth.hash_password(password)
        self.assertNotEqual(first, second)
        self.assertTrue(self.auth.verify_password(password, first))
        self.assertFalse(self.auth.verify_password("wrong", first))
        self.db.conn.execute("INSERT INTO users(username,password) VALUES (?,?)",
                             ("legacy-user", hashlib.sha256(password.encode()).hexdigest()))
        self.db.conn.commit()
        self.assertTrue(self.auth.login("legacy-user", password))
        stored = self.db.conn.execute("SELECT password FROM users WHERE username=?", ("legacy-user",)).fetchone()[0]
        self.assertTrue(stored.startswith("pbkdf2_sha256$"))

    def test_password_change_preserves_existing_vault_access(self):
        old, new = "Example-passphrase-3", "Example-passphrase-4"
        self.assertTrue(self.auth.signup("rotate-user", old))
        self.db.conn.execute("INSERT INTO files(id,user,original_name,path,hash,timestamp) VALUES (?,?,?,?,?,?)",
                             ("synthetic-1", "rotate-user", "test.bin", "fake", "hash", "now"))
        self.db.conn.commit()
        self.assertEqual(self.auth.change_password_if_empty("rotate-user", old, new), "files_exist")
        self.assertTrue(self.auth.login("rotate-user", old))
        self.db.conn.execute("DELETE FROM files WHERE id=?", ("synthetic-1",))
        self.db.conn.commit()
        self.assertEqual(self.auth.change_password_if_empty("rotate-user", old, new), "changed")
        self.assertFalse(self.auth.login("rotate-user", old))
        self.assertTrue(self.auth.login("rotate-user", new))

    def test_safe_file_paths(self):
        _, file_path = self.files.save_encrypted_file("../test", b"ciphertext", "../../test")
        self.assertTrue(Path(file_path).resolve().is_relative_to(Path("vault").resolve()))
        self.assertTrue(Path(file_path).exists())

if __name__ == "__main__":
    unittest.main()
