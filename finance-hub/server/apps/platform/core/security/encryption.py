"""
Field encryption, behind one abstraction.

Today: NoOpCipher (plain text) so you can build. It is blocked in production settings.
Later: FernetCipher (ready below), then optionally a KMS-backed cipher. Switch with
the FIELD_CIPHER setting. No model or service code changes.
"""
from abc import ABC, abstractmethod
from functools import lru_cache


class FieldCipher(ABC):
    @abstractmethod
    def encrypt(self, plaintext: str) -> str:
        ...

    @abstractmethod
    def decrypt(self, token: str) -> str:
        ...


class NoOpCipher(FieldCipher):
    """DEVELOPMENT ONLY. Stores text unchanged."""

    def encrypt(self, plaintext: str) -> str:
        return plaintext

    def decrypt(self, token: str) -> str:
        return token


class FernetCipher(FieldCipher):
    """Symmetric encryption with key rotation (first key encrypts, all keys can decrypt)."""

    def __init__(self, keys):
        from cryptography.fernet import Fernet, MultiFernet

        if not keys:
            raise ValueError("FIELD_ENCRYPTION_KEYS is empty")
        self._fernet = MultiFernet([Fernet(k.encode() if isinstance(k, str) else k) for k in keys])

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode("utf-8")).decode("ascii")

    def decrypt(self, token: str) -> str:
        return self._fernet.decrypt(token.encode("ascii")).decode("utf-8")


@lru_cache(maxsize=1)
def get_cipher() -> FieldCipher:
    from django.conf import settings
    from django.utils.module_loading import import_string

    cls = import_string(settings.FIELD_CIPHER)
    if cls is FernetCipher:
        return cls(settings.FIELD_ENCRYPTION_KEYS)
    return cls()
