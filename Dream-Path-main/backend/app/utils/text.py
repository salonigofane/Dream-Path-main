from __future__ import annotations

import math
import re
from collections import Counter
from difflib import SequenceMatcher


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "with",
    "your",
    "you",
    "using",
    "build",
    "built",
    "role",
    "job",
}


def normalize_phrase(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip()).lower()


def slugify(value: str) -> str:
    value = normalize_phrase(value)
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def unique_list(values):
    seen = set()
    result = []
    for value in values:
        cleaned = str(value).strip()
        if cleaned and cleaned.lower() not in seen:
            seen.add(cleaned.lower())
            result.append(cleaned)
    return result


def normalize_list_input(value):
    if not value:
        return []
    if isinstance(value, list):
        return unique_list(value)
    separators = re.split(r"[\n,;|]+", str(value))
    return unique_list(separators)


def tokenize_keywords(text: str):
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9.+#/ -]{1,}", text or "")
    tokens = []
    for word in words:
        token = normalize_phrase(word)
        if token and token not in STOPWORDS and len(token) > 1:
            tokens.append(token)
    return tokens


def extract_top_keywords(text: str, limit: int = 12):
    counts = {}
    for token in tokenize_keywords(text):
        counts[token] = counts.get(token, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [token for token, _count in ranked[:limit]]


def similarity_tokens(text: str, ngram_range=(1, 2)):
    words = [
        token.strip(".-/")
        for token in re.findall(r"[a-z0-9+#./-]+", normalize_phrase(text))
    ]
    words = [token for token in words if token and token not in STOPWORDS and len(token) > 1]
    if not words:
        return []

    lower_ngram, upper_ngram = ngram_range
    tokens = []
    for ngram_size in range(lower_ngram, upper_ngram + 1):
        if ngram_size == 1:
            tokens.extend(words)
            continue
        tokens.extend(" ".join(words[index : index + ngram_size]) for index in range(len(words) - ngram_size + 1))
    return tokens


def text_similarity(left: str, right: str, ngram_range=(1, 2)) -> float:
    scores = rank_texts_by_similarity([left], right, ngram_range=ngram_range)
    return scores[0] if scores else 0.0


def rank_texts_by_similarity(texts, query: str, ngram_range=(1, 2)):
    documents = [*texts, query]
    tokenized_documents = [similarity_tokens(text, ngram_range=ngram_range) for text in documents]
    if not tokenized_documents[-1]:
        return [0.0 for _ in texts]

    doc_count = len(tokenized_documents)
    document_frequency = Counter()
    for tokens in tokenized_documents:
        document_frequency.update(set(tokens))

    vectors = [_tfidf_vector(tokens, document_frequency, doc_count) for tokens in tokenized_documents]
    query_vector = vectors[-1]
    return [_cosine_similarity(vector, query_vector) for vector in vectors[:-1]]


def _tfidf_vector(tokens, document_frequency, doc_count):
    if not tokens:
        return {}

    term_frequency = Counter(tokens)
    total_terms = sum(term_frequency.values()) or 1
    vector = {}
    for token, count in term_frequency.items():
        tf = count / total_terms
        idf = math.log((1 + doc_count) / (1 + document_frequency[token])) + 1
        vector[token] = tf * idf
    return vector


def _cosine_similarity(left_vector, right_vector):
    if not left_vector or not right_vector:
        return 0.0

    common_terms = set(left_vector) & set(right_vector)
    numerator = sum(left_vector[term] * right_vector[term] for term in common_terms)
    left_norm = math.sqrt(sum(weight * weight for weight in left_vector.values()))
    right_norm = math.sqrt(sum(weight * weight for weight in right_vector.values()))
    if not left_norm or not right_norm:
        return 0.0
    return numerator / (left_norm * right_norm)


def fuzzy_match(needle: str, haystack):
    needle_normalized = normalize_phrase(needle)
    for candidate in haystack:
        candidate_normalized = normalize_phrase(candidate)
        if needle_normalized == candidate_normalized:
            return candidate
        if needle_normalized in candidate_normalized or candidate_normalized in needle_normalized:
            return candidate
        if SequenceMatcher(None, needle_normalized, candidate_normalized).ratio() >= 0.84:
            return candidate
    return None


def clamp(value, minimum, maximum):
    return max(minimum, min(value, maximum))
