"""Encryption helpers."""

from cryptography.fernet import Fernet

from . import config


def get_key() -> str | None:
    """Return the encryption key if configured."""
    return config.get_encryption_key()


def encrypt(content: str) -> str:
    """Encrypt the content using the key from the environment."""
    key = get_key()
    if key:
        fernet = Fernet(key.encode())
        return fernet.encrypt(content.encode()).decode()
    return content


def decrypt(content: str) -> str:
    """Decrypt the content using the key from the environment."""
    key = get_key()
    if key:
        fernet = Fernet(key.encode())
        return fernet.decrypt(content.encode()).decode()
    return content
