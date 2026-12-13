import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"ENC1"
SALT_SIZE = 16
NONCE_SIZE = 12
TAG_SIZE = 16
HEADER_SIZE = len(MAGIC) + SALT_SIZE + NONCE_SIZE
ENVELOPE_OVERHEAD = HEADER_SIZE + TAG_SIZE


def _derive_key(password: str, salt: bytes) -> bytes:
    if not password:
        raise ValueError("Password must not be empty.")
    return Scrypt(salt=salt, length=32, n=2**17, r=8, p=1).derive(
        password.encode("utf-8")
    )


def encrypt(data: bytes, password: str) -> bytes:
    """Encrypt data into a versioned, password-protected envelope."""

    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    header = MAGIC + salt + nonce
    cipher = AESGCM(_derive_key(password, salt))
    return header + cipher.encrypt(nonce, data, header)


def decrypt(data: bytes, password: str) -> bytes:
    """Authenticate and decrypt a password-protected envelope."""

    if len(data) < HEADER_SIZE + TAG_SIZE or not data.startswith(MAGIC):
        raise ValueError("Invalid encrypted payload.")
    salt = data[len(MAGIC):len(MAGIC) + SALT_SIZE]
    nonce = data[HEADER_SIZE - NONCE_SIZE:HEADER_SIZE]
    cipher = AESGCM(_derive_key(password, salt))
    try:
        return cipher.decrypt(nonce, data[HEADER_SIZE:], data[:HEADER_SIZE])
    except InvalidTag:
        raise ValueError("Incorrect password or damaged encrypted payload.") from None
