from django.db import models

from apps.platform.core.security.encryption import get_cipher


class MoneyField(models.DecimalField):
    """NUMERIC(14,2). Always Decimal, never float."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_digits", 14)
        kwargs.setdefault("decimal_places", 2)
        super().__init__(*args, **kwargs)


class EncryptedTextField(models.TextField):
    """
    Encrypted at rest through the configured FieldCipher.
    Limits: cannot be filtered or sorted by value in SQL. Keep a masked/hashed helper column if needed.
    """

    description = "Text encrypted at rest"

    def get_prep_value(self, value):
        value = super().get_prep_value(value)
        if value is None:
            return None
        return get_cipher().encrypt(value)

    def from_db_value(self, value, expression, connection):
        if value is None:
            return None
        return get_cipher().decrypt(value)
