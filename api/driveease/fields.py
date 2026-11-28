"""Application-level encryption for data that should not be readable in a DB dump."""

import json

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.db import models


def _cipher():
    return Fernet(settings.DATA_ENCRYPTION_KEY.encode())


def _decrypt(value):
    if not isinstance(value, str) or not value.startswith("gAAAA"):
        return value
    try:
        return _cipher().decrypt(value.encode()).decode()
    except InvalidToken as exc:
        raise ValueError("Unable to decrypt protected data.") from exc


class EncryptedCharField(models.CharField):
    def from_db_value(self, value, expression, connection):
        return _decrypt(value)

    def to_python(self, value):
        return _decrypt(value)

    def get_prep_value(self, value):
        if value is None or value == "":
            return value
        return _cipher().encrypt(str(value).encode()).decode()


class EncryptedTextField(models.TextField):
    def from_db_value(self, value, expression, connection):
        return _decrypt(value)

    def to_python(self, value):
        return _decrypt(value)

    def get_prep_value(self, value):
        if value is None or value == "":
            return value
        return _cipher().encrypt(str(value).encode()).decode()


class EncryptedJSONField(models.JSONField):
    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                pass
        decrypted = _decrypt(value)
        if isinstance(decrypted, str):
            return json.loads(decrypted)
        return decrypted

    def get_prep_value(self, value):
        if value is None:
            return value
        serialized = json.dumps(value, separators=(",", ":"))
        return _cipher().encrypt(serialized.encode()).decode()
