from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from app.db import get_db_safe


def register_user(payload):
    db = get_db_safe()
    if db is None:
        return None, "MongoDB is required for registration."

    email = (payload.get("email") or "").strip().lower()
    name = (payload.get("name") or "").strip()
    password = payload.get("password") or ""

    if not email or not name or len(password) < 6:
        return None, "Name, email, and a password with at least 6 characters are required."

    existing = db.users.find_one({"email": email})
    if existing:
        return None, "An account with this email already exists."

    user = {
        "name": name,
        "email": email,
        "password_hash": generate_password_hash(password),
        "created_at": datetime.now(timezone.utc),
    }
    inserted = db.users.insert_one(user)
    token = _encode_token(str(inserted.inserted_id), email, name)
    return {"token": token, "user": {"id": str(inserted.inserted_id), "name": name, "email": email}}, None


def authenticate_user(payload):
    db = get_db_safe()
    if db is None:
        return None, "MongoDB is required for login."

    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    user = db.users.find_one({"email": email})
    if not user or not check_password_hash(user["password_hash"], password):
        return None, "Invalid email or password."

    token = _encode_token(str(user["_id"]), user["email"], user["name"])
    return {"token": token, "user": {"id": str(user["_id"]), "name": user["name"], "email": user["email"]}}, None


def decode_token(token: str):
    try:
        return jwt.decode(
            token,
            current_app.config["SECRET_KEY"],
            algorithms=["HS256"],
            options={"verify_signature": True, "require": ["exp", "sub", "email"]},
        )
    except jwt.PyJWTError:
        return None


def _encode_token(user_id: str, email: str, name: str):
    payload = {
        "sub": user_id,
        "email": email,
        "name": name,
        "exp": datetime.now(timezone.utc) + timedelta(days=7),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")
