"""Lightweight rule-based lemmatisation for English and Arabic.

No statistical model: irregular forms are listed, regular forms are handled by
ordered suffix rules, and unrecognised words are returned unchanged so that a
missing lemma never becomes a false positive.
"""

from __future__ import annotations

import re

IRREGULAR: dict[str, str] = {
    "am": "be", "is": "be", "are": "be", "was": "be", "were": "be", "been": "be", "being": "be",
    "has": "have", "had": "have", "having": "have",
    "does": "do", "did": "do", "done": "do", "doing": "do",
    "went": "go", "gone": "go", "goes": "go",
    "ate": "eat", "eaten": "eat", "eats": "eat",
    "drank": "drink", "drunk": "drink", "drinks": "drink",
    "bought": "buy", "buys": "buy",
    "sold": "sell", "sells": "sell",
    "made": "make", "makes": "make",
    "wrote": "write", "written": "write", "writes": "write",
    "took": "take", "taken": "take", "takes": "take",
    "gave": "give", "given": "give", "gives": "give",
    "got": "get", "gotten": "get", "gets": "get",
    "knew": "know", "known": "know", "knows": "know",
    "thought": "think", "thinks": "think",
    "said": "say", "says": "say",
    "told": "tell", "tells": "tell",
    "found": "find", "finds": "find",
    "children": "child", "men": "man", "women": "woman",
    "people": "person", "persons": "person",
    "feet": "foot", "teeth": "tooth",
    "mice": "mouse",
    "knives": "knife", "wives": "wife", "lives": "life",
    "leaves": "leaf",
    "money": "money", "monies": "money",
    "data": "data",
    "media": "medium",
}

_VERB_SUFFIXES = (
    ("ying", "y"),
    ("ying", "ie"),
    ("ing", ""),
    ("ing", "e"),
    ("ied", "y"),
    ("ed", ""),
    ("ed", "e"),
    ("ies", "y"),
    ("sses", "ss"),
    ("shes", "sh"),
    ("ches", "ch"),
    ("xes", "x"),
    ("zes", "z"),
    ("es", "e"),
    ("s", ""),
    ("ly", ""),
)

_DOUBLE_CONSONANT = re.compile(r"([b-df-hj-np-tv-z])\1$")


def lemmatize(word: str) -> str:
    """Return a deterministic lemma for an English token."""
    lower = word.lower().strip()
    if not lower:
        return lower
    if lower in IRREGULAR:
        return IRREGULAR[lower]
    if len(lower) <= 3 or any(ch.isdigit() for ch in lower):
        return lower
    for suffix, replacement in _VERB_SUFFIXES:
        if not lower.endswith(suffix):
            continue
        stem = lower[: -len(suffix)] + replacement
        if len(stem) < 2:
            continue
        if suffix in {"ing", "ed"} and _DOUBLE_CONSONANT.search(stem):
            stem = stem[:-1]
        # Guard against nonsense stemming of short nouns.
        if len(stem) >= 3:
            return stem
    return lower


ARABIC_PREFIXES = ("ال", "وال", "بال", "كال", "فال", "لل", "وب", "ول", "ب", "ل", "ف", "و", "ك")
ARABIC_SUFFIXES = ("هما", "كما", "هم", "هن", "كم", "كن", "نا", "ها", "ه", "ك", "ي", "ون", "ين", "ات", "ان", "ة")


def lemmatize_arabic(word: str) -> str:
    """Very light Arabic stemmer: strip common prefixes then suffixes."""
    if not word:
        return word
    result = word
    for prefix in ARABIC_PREFIXES:
        if result.startswith(prefix) and len(result) - len(prefix) >= 3:
            result = result[len(prefix) :]
            break
    for suffix in ARABIC_SUFFIXES:
        if result.endswith(suffix) and len(result) - len(suffix) >= 2:
            result = result[: -len(suffix)]
            break
    return result


def lemmatize_tokens(tokens: list[str]) -> list[str]:
    return [lemmatize(t) for t in tokens]
