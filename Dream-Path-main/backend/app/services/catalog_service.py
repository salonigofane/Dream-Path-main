from app.data.catalog import CERTIFICATION_LIBRARY, LEARNING_RESOURCE_LIBRARY, MENTORSHIP_TRACKS, ROLE_LIBRARY
from app.db import get_db_safe
from app.services.nlp_service import fuzzy_match_skill
from app.utils.text import normalize_phrase


def list_role_profiles():
    documents = _load_collection("role_profiles", ROLE_LIBRARY)
    return sorted(documents, key=lambda item: item["title"])


def list_learning_resources():
    return _load_collection("learning_resources", LEARNING_RESOURCE_LIBRARY)


def list_certifications():
    return _load_collection("certifications", CERTIFICATION_LIBRARY)


def list_mentorship_tracks():
    return MENTORSHIP_TRACKS


def resolve_role_profile(role_name: str):
    roles = list_role_profiles()
    if not role_name:
        return roles[0]

    normalized = normalize_phrase(role_name)
    for role in roles:
        if normalize_phrase(role["title"]) == normalized:
            return role
        if normalize_phrase(role["slug"]) == normalized:
            return role

    # Use fuzzywuzzy matching via nlp_service
    titles = [role["title"] for role in roles]
    matched_title = fuzzy_match_skill(role_name, titles)
    if matched_title:
        return next(role for role in roles if role["title"] == matched_title)

    best_role = roles[0]
    best_overlap = -1
    query_terms = set(normalized.split())
    for role in roles:
        role_terms = set(normalize_phrase(role["title"]).split()) | set(normalize_phrase(role["description"]).split())
        overlap = len(query_terms & role_terms)
        if overlap > best_overlap:
            best_overlap = overlap
            best_role = role
    return best_role


def _load_collection(collection_name, fallback):
    db = get_db_safe()
    if db is None:
        return fallback

    try:
        documents = list(db[collection_name].find({}, {"_id": 0}))
        return documents or fallback
    except Exception:
        return fallback
