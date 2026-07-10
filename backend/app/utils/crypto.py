"""Cryptographic utilities for CSD key encryption."""
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def derive_encryption_key(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
    """Derive a 32-byte Fernet key from a password using PBKDF2."""
    if salt is None:
        salt = os.urandom(16)
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))
    return salt, key


def encrypt_csd_key(key_data: bytes, password: str) -> tuple[bytes, bytes]:
    """Encrypt CSD private key with password. Returns (salt, encrypted_data)."""
    salt, derived_key = derive_encryption_key(password)
    fernet = Fernet(derived_key)
    encrypted = fernet.encrypt(key_data)
    return salt, encrypted


def decrypt_csd_key(encrypted_data: bytes, salt: bytes, password: str) -> bytes:
    """Decrypt CSD private key. Returns decrypted key bytes."""
    _, derived_key = derive_encryption_key(password, salt)
    fernet = Fernet(derived_key)
    return fernet.decrypt(encrypted_data)
