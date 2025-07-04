import os
from unittest.mock import patch
from cryptography.fernet import Fernet

from pka.crypto import get_key, encrypt, decrypt


@patch.dict(os.environ, {"PKA_ENC_KEY": "test_key"})
def test_get_key_when_set():
    """Test that the encryption key is returned when the environment variable is set."""
    assert get_key() == "test_key"


def test_get_key_when_not_set():
    """Test that None is returned when the encryption key environment variable is not set."""
    if "PKA_ENC_KEY" in os.environ:
        del os.environ["PKA_ENC_KEY"]
    assert get_key() is None


FERNET_KEY = Fernet.generate_key().decode()


@patch.dict(os.environ, {"PKA_ENC_KEY": FERNET_KEY})
def test_encrypt_when_key_set():
    """Test that content is encrypted when a key is set."""
    content = "some secret content"
    encrypted_content = encrypt(content)
    assert encrypted_content != content
    assert isinstance(encrypted_content, str)


def test_encrypt_when_key_not_set():
    """Test that content remains unchanged when no key is set."""
    if "PKA_ENC_KEY" in os.environ:
        del os.environ["PKA_ENC_KEY"]
    content = "some public content"
    encrypted_content = encrypt(content)
    assert encrypted_content == content


@patch.dict(os.environ, {"PKA_ENC_KEY": FERNET_KEY})
def test_decrypt_when_key_set():
    """Test that encrypted content is decrypted when a key is set."""
    content = "some secret content"
    encrypted_content = encrypt(content)
    decrypted_content = decrypt(encrypted_content)
    assert decrypted_content == content


@patch.dict(os.environ, {"PKA_ENC_KEY": FERNET_KEY})
def test_decrypt_when_key_not_set():
    """Test that content remains unchanged when no key is set."""
    if "PKA_ENC_KEY" in os.environ:
        del os.environ["PKA_ENC_KEY"]
    content = "some public content"
    decrypted_content = decrypt(content)
    assert decrypted_content == content


@patch.dict(os.environ, {"PKA_ENC_KEY": FERNET_KEY})
def test_encrypt_decrypt_roundtrip():
    """Test that content remains the same after an encrypt-decrypt roundtrip."""
    original_content = "This is a roundtrip test!"
    encrypted = encrypt(original_content)
    decrypted = decrypt(encrypted)
    assert decrypted == original_content
