"""Simple encryption utilities for the PKA."""

from __future__ import annotations

import os
from typing import Optional

from cryptography.fernet import Fernet


_ENV_KEY = "PKA_ENC_KEY"


def _get_key() -> Optional[bytes]:
    key_str = os.environ.get(_ENV_KEY)
    if key_str:
        return key_str.encode()
    return None


def encrypt(text: str) -> str:
    """Encrypt text using a key from ``PKA_ENC_KEY``.

    If no key is configured, the text is returned unchanged.

    Args:
        text: Plain text to encrypt.

    Returns:
        Encrypted text or original text if encryption is disabled.
    """

    key = _get_key()
    if not key:
        return text
    cipher = Fernet(key)
    return cipher.encrypt(text.encode()).decode()


def decrypt(token: str) -> str:
    """Decrypt text using the ``PKA_ENC_KEY`` environment variable.

    If no key is configured, the token is returned unchanged.

    Args:
        token: Encrypted text to decrypt.

    Returns:
        Decrypted text or the original token if encryption is disabled.
    """

    key = _get_key()
    if not key:
        return token
    cipher = Fernet(key)
    return cipher.decrypt(token.encode()).decode()

