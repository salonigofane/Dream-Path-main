"""
Firebase Admin SDK integration.

Provides Firebase token verification for the /api/auth/verify endpoint
while keeping the existing JWT auth system intact for backward compatibility.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone

from flask import current_app

_firebase_app = None
_init_attempted = False


def _ensure_firebase():
    """Initialise the Firebase Admin SDK once using service-account credentials."""
    global _firebase_app, _init_attempted

    if _init_attempted:
        return _firebase_app
    _init_attempted = True

    try:
        import firebase_admin
        from firebase_admin import credentials

        cred_path = current_app.config.get("FIREBASE_CREDENTIALS_PATH", "")
        project_id = current_app.config.get("FIREBASE_PROJECT_ID", "")

        if cred_path and os.path.isfile(cred_path):
            cred = credentials.Certificate(cred_path)
            _firebase_app = firebase_admin.initialize_app(cred)
            current_app.logger.info("Firebase Admin SDK initialised from service-account file.")
        elif project_id:
            # Application Default Credentials (e.g. on GCP / Cloud Run)
            _firebase_app = firebase_admin.initialize_app(options={"projectId": project_id})
            current_app.logger.info("Firebase Admin SDK initialised with project ID: %s", project_id)
        else:
            current_app.logger.warning(
                "Firebase credentials not configured. "
                "Set FIREBASE_CREDENTIALS_PATH or FIREBASE_PROJECT_ID in .env."
            )
    except Exception as error:
        current_app.logger.warning("Firebase Admin SDK init failed: %s", error)

    return _firebase_app


def verify_firebase_token(id_token: str) -> dict | None:
    """Verify a Firebase ID token and return the decoded claims.

    Returns ``None`` when verification fails or Firebase is not configured.
    """
    app = _ensure_firebase()
    if app is None:
        return None

    try:
        from firebase_admin import auth

        decoded = auth.verify_id_token(id_token)
        return {
            "uid": decoded.get("uid", ""),
            "email": decoded.get("email", ""),
            "name": decoded.get("name", ""),
            "picture": decoded.get("picture", ""),
            "email_verified": decoded.get("email_verified", False),
            "provider": decoded.get("firebase", {}).get("sign_in_provider", ""),
        }
    except Exception as error:
        current_app.logger.warning("Firebase token verification failed: %s", error)
        return None


def get_or_create_firebase_user(claims: dict, db) -> dict:
    """Find or insert a user document in MongoDB from verified Firebase claims.

    This bridges Firebase auth with the existing users collection.
    """
    email = (claims.get("email") or "").strip().lower()
    if not email or db is None:
        return {
            "uid": claims.get("uid", ""),
            "name": claims.get("name", ""),
            "email": email,
            "provider": "firebase",
        }

    existing = db.users.find_one({"email": email})
    if existing:
        if not existing.get("firebase_uid"):
            db.users.update_one(
                {"email": email},
                {
                    "$set": {
                        "firebase_uid": claims.get("uid", ""),
                        "auth_provider": claims.get("provider", "firebase"),
                        "updated_at": datetime.now(timezone.utc),
                    }
                },
            )
        return {
            "id": str(existing["_id"]),
            "uid": claims.get("uid", ""),
            "name": existing.get("name", claims.get("name", "")),
            "email": email,
            "provider": "firebase",
        }

    user_doc = {
        "name": claims.get("name") or email.split("@")[0],
        "email": email,
        "firebase_uid": claims.get("uid", ""),
        "auth_provider": claims.get("provider", "firebase"),
        "picture": claims.get("picture", ""),
        "created_at": datetime.now(timezone.utc),
    }
    inserted = db.users.insert_one(user_doc)
    return {
        "id": str(inserted.inserted_id),
        "uid": claims.get("uid", ""),
        "name": user_doc["name"],
        "email": email,
        "provider": "firebase",
    }
