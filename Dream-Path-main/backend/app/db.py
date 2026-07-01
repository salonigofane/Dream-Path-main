from __future__ import annotations

from typing import Iterable

from flask import current_app, g
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.data.catalog import CERTIFICATION_LIBRARY, LEARNING_RESOURCE_LIBRARY, MARKET_LIBRARY, ROLE_LIBRARY


def init_db(app):
    app.teardown_appcontext(close_db)


def get_db_safe():
    try:
        return get_db()
    except PyMongoError:
        return None
    except Exception:
        return None


def get_db():
    if "mongo_db" not in g:
        client = MongoClient(
            current_app.config["MONGO_URI"],
            serverSelectionTimeoutMS=1500,
            connectTimeoutMS=1500,
        )
        db = client[current_app.config["MONGO_DB_NAME"]]
        db.command("ping")
        g.mongo_client = client
        g.mongo_db = db
    return g.mongo_db


def close_db(_error=None):
    client = g.pop("mongo_client", None)
    g.pop("mongo_db", None)
    if client is not None:
        client.close()


def initialize_catalog():
    db = get_db_safe()
    if db is None:
        current_app.logger.warning("MongoDB unavailable. DreamPath will run with in-memory catalog data.")
        return

    _seed_collection(db, "role_profiles", ROLE_LIBRARY, "slug")
    _seed_collection(db, "learning_resources", LEARNING_RESOURCE_LIBRARY, "slug")
    _seed_collection(db, "certifications", CERTIFICATION_LIBRARY, "slug")
    _seed_collection(db, "market_signals", MARKET_LIBRARY, "slug")

    db.users.create_index("email", unique=True)
    db.career_analyses.create_index("created_at")
    db.user_progress.create_index([("user_email", 1), ("dream_role", 1)], unique=True)


def _seed_collection(db, collection_name: str, documents: Iterable[dict], key_field: str):
    collection = db[collection_name]
    for document in documents:
        collection.update_one(
            {key_field: document[key_field]},
            {"$set": document},
            upsert=True,
        )
