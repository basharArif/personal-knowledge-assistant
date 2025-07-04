import os
from cryptography.fernet import Fernet


def get_key():
    """Get the encryption key from the environment variable."""
    return os.environ.get("PKA_ENC_KEY")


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
