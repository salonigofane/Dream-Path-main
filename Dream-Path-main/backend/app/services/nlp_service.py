"""
NLP Service – centralises spaCy, scikit-learn TF-IDF, and fuzzywuzzy logic.

All heavy NLP operations go through this module so the rest of the
application stays decoupled from specific library versions.
"""

from __future__ import annotations

import re
from typing import List, Sequence

from fuzzywuzzy import fuzz

_nlp = None


def _get_nlp():
    """Return a spaCy Language instance, loading it once on first call."""
    global _nlp
    if _nlp is None:
        try:
            import spacy

            try:
                _nlp = spacy.load("en_core_web_sm")
            except OSError:
                from spacy.cli import download

                download("en_core_web_sm")
                _nlp = spacy.load("en_core_web_sm")
        except Exception:
            _nlp = None
    return _nlp


def extract_entities(text: str) -> List[str]:
    """Extract named entities and noun chunks from *text* using spaCy."""
    nlp = _get_nlp()
    if nlp is None or not text:
        return _fallback_extract(text)

    doc = nlp(text)
    entities: list[str] = []

    # Named entities
    for ent in doc.ents:
        cleaned = ent.text.strip()
        if cleaned and len(cleaned) > 1:
            entities.append(cleaned)

    # Noun chunks (often capture technical terms spaCy misses as NER)
    for chunk in doc.noun_chunks:
        cleaned = chunk.text.strip()
        if cleaned and len(cleaned) > 1 and cleaned.lower() not in {e.lower() for e in entities}:
            entities.append(cleaned)

    return entities if entities else _fallback_extract(text)


def normalize_skill_spacy(skill: str) -> str:
    """Normalise a skill string using spaCy lemmatisation."""
    nlp = _get_nlp()
    if nlp is None or not skill:
        return skill.strip().lower()

    doc = nlp(skill.strip())
    return " ".join(token.lemma_.lower() for token in doc if not token.is_space).strip()


def extract_keywords_spacy(text: str, limit: int = 14) -> List[str]:
    """Extract top technical keywords from *text* using spaCy POS tagging."""
    nlp = _get_nlp()
    if nlp is None or not text:
        return _fallback_keywords(text, limit)

    doc = nlp(text)
    freq: dict[str, int] = {}

    for token in doc:
        if token.is_stop or token.is_punct or token.is_space or len(token.text) < 2:
            continue
        if token.pos_ in {"NOUN", "PROPN", "ADJ"}:
            lemma = token.lemma_.lower().strip()
            if lemma:
                freq[lemma] = freq.get(lemma, 0) + 1

    for ent in doc.ents:
        term = ent.text.strip().lower()
        if term and len(term) > 1:
            freq[term] = freq.get(term, 0) + 2
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [term for term, _ in ranked[:limit]]


def tfidf_cosine_similarity(text_a: str, text_b: str) -> float:
    """Compute cosine similarity between two texts using sklearn TF-IDF."""
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        if not text_a or not text_b:
            return 0.0

        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([text_a, text_b])
        score = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
        return round(float(score), 4)
    except Exception:
        return 0.0


def tfidf_rank_texts(texts: Sequence[str], query: str) -> List[float]:
    """Rank a sequence of *texts* against a *query* using sklearn TF-IDF."""
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        if not texts or not query:
            return [0.0] * len(texts)

        corpus = list(texts) + [query]
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform(corpus)
        scores = cosine_similarity(matrix[-1:], matrix[:-1])[0]
        return [round(float(s), 4) for s in scores]
    except Exception:
        return [0.0] * len(texts)



def fuzzy_match_skill(needle: str, haystack: Sequence[str], threshold: int = 80) -> str | None:
    """Find the best fuzzy match for *needle* in *haystack*.

    Uses fuzzywuzzy token_sort_ratio which handles word-order variations
    (e.g. 'React.js' vs 'ReactJS').
    """
    if not needle or not haystack:
        return None

    needle_lower = needle.strip().lower()
    best_match = None
    best_score = 0

    for candidate in haystack:
        candidate_lower = candidate.strip().lower()
        if needle_lower == candidate_lower:
            return candidate
        if needle_lower in candidate_lower or candidate_lower in needle_lower:
            return candidate

        score = fuzz.token_sort_ratio(needle_lower, candidate_lower)
        if score > best_score:
            best_score = score
            best_match = candidate

    return best_match if best_score >= threshold else None


def fuzzy_ats_score(resume_keywords: Sequence[str], job_keywords: Sequence[str], threshold: int = 75) -> dict:
    """Compute ATS match using fuzzywuzzy partial-ratio matching.

    Returns dict with ``ats_score``, ``matched_keywords``, ``missing_keywords``.
    """
    if not job_keywords:
        return {"ats_score": 0, "matched_keywords": [], "missing_keywords": []}

    matched = []
    missing = []

    for jk in job_keywords:
        found = False
        for rk in resume_keywords:
            if fuzz.partial_ratio(jk.lower(), rk.lower()) >= threshold:
                matched.append(jk)
                found = True
                break
        if not found:
            missing.append(jk)

    ats_score = round((len(matched) / max(len(job_keywords), 1)) * 100)
    return {"ats_score": ats_score, "matched_keywords": matched, "missing_keywords": missing}


def _fallback_extract(text: str) -> List[str]:
    """Simple regex tokeniser used when spaCy is unavailable."""
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9.+#/-]{1,}", text or "")
    seen: set[str] = set()
    result: list[str] = []
    for w in words:
        lower = w.strip().lower()
        if lower and lower not in seen and len(lower) > 1:
            seen.add(lower)
            result.append(w.strip())
    return result


def _fallback_keywords(text: str, limit: int) -> List[str]:
    """Simple frequency-based keyword extractor used when spaCy is unavailable."""
    _STOP = {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "in", "is", "it", "of", "on", "or", "that", "the", "to", "with",
        "your", "you", "using", "build", "built", "role", "job",
    }
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9.+#/-]{1,}", text or "")
    freq: dict[str, int] = {}
    for t in tokens:
        lower = t.strip().lower()
        if lower and lower not in _STOP and len(lower) > 1:
            freq[lower] = freq.get(lower, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [term for term, _ in ranked[:limit]]
