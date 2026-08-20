from __future__ import annotations

import bcrypt

from database.db import db
from models.user import User


def authenticate(username: str, password: str) -> User | None:
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    )
    row = cursor.fetchone()
    if row is None:
        return None

    stored_hash = row.password_hash.encode("utf-8")
    if not bcrypt.checkpw(password.encode("utf-8"), stored_hash):
        return None

    return User(
        id=int(row.id),
        username=str(row.username),
        password_hash=str(row.password_hash),
        role=str(row.role),
    )
