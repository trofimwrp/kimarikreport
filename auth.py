"""Авторизация менеджера."""

import hashlib


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


DEFAULT_USERNAME = "manager"
DEFAULT_PASSWORD = "manager123"
