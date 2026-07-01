"""
Authentication routes – Firebase token verification.

The /register and /login endpoints live on the legacy api_bp (app/api/routes.py)
for backward compatibility. This blueprint adds only the Firebase verify endpoint.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.db import get_db_safe
from app.services.firebase_service import get_or_create_firebase_user, verify_firebase_token

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/verify")
def verify_firebase():
    """Verify a Firebase ID token and create/fetch user session.

    Expects JSON body: ``{ "id_token": "..." }``
    Returns the user object and a local JWT token for subsequent API calls.
    """
    payload = request.get_json(silent=True) or {}
    id_token = payload.get("id_token", "")

    if not id_token:
        return jsonify({"error": "id_token is required."}), 400

    claims = verify_firebase_token(id_token)
    if claims is None:
        return jsonify({
            "error": "Invalid or expired Firebase token. Ensure Firebase is configured on the server."
        }), 401

    # Bridge Firebase user into MongoDB and issue a local JWT
    db = get_db_safe()
    user_info = get_or_create_firebase_user(claims, db)

    # Issue a local JWT so the rest of the API works with the existing auth flow
    from app.services.auth_service import _encode_token

    local_token = _encode_token(
        user_id=user_info.get("id") or user_info.get("uid", ""),
        email=user_info.get("email", ""),
        name=user_info.get("name", ""),
    )

    return jsonify({
        "token": local_token,
        "user": {
            "id": user_info.get("id") or user_info.get("uid", ""),
            "name": user_info.get("name", ""),
            "email": user_info.get("email", ""),
            "provider": user_info.get("provider", "firebase"),
        },
        "firebase_claims": {
            "uid": claims.get("uid", ""),
            "email_verified": claims.get("email_verified", False),
            "provider": claims.get("provider", ""),
        },
    })
