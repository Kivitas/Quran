"""Sentence segmentation and shallow clause structure."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .grammar import SUBORDINATORS
from .lemmatizer import lemmatize
from .tokenizer import Token, tokenize

_ABBREVIATIONS = {"mr", "mrs", "ms", "dr", "prof", "e.g", "i.e", "etc", "vs", "no", "st"}


@dataclass
class Clause:
    text: str
    kind: str = "main"
    connector: str = ""
    tokens: list[Token] = field(default_factory=list)


@dataclass
class Document:
    text: str
    sentences: list[str] = field(default_factory=list)
    clauses: list[Clause] = field(default_factory=list)
    tokens: list[Token] = field(default_factory=list)
    lemmas: list[str] = field(default_factory=list)

    @property
    def words(self) -> list[str]:
        return [t.lower for t in self.tokens if t.is_word]

    def clause_texts(self) -> list[str]:
        return [c.text for c in self.clauses]


def segment_sentences(text: str) -> list[str]:
    """Split on sentence-final punctuation, respecting common abbreviations."""
    text = text.strip()
    if not text:
        return []
    sentences: list[str] = []
    start = 0
    for match in re.finditer(r"[.!?]+(?=\s+[A-Z0-9\"']|\s*$)", text):
        candidate = text[start : match.end()].strip()
        if not candidate:
            continue
        # Do not split after a known abbreviation.
        tail = candidate[:-1].split()[-1].lower().strip(".") if candidate[:-1].strip() else ""
        if tail in _ABBREVIATIONS:
            continue
        sentences.append(candidate)
        start = match.end()
    remainder = text[start:].strip()
    if remainder:
        sentences.append(remainder)
    return sentences or [text]


def split_clauses(sentence: str) -> list[Clause]:
    """Split a sentence at subordinating conjunctions and commas."""
    tokens = tokenize(sentence)
    clauses: list[Clause] = []
    current: list[Token] = []
    current_kind = "main"
    connector = ""
    for token in tokens:
        lower = token.lower
        if token.kind.value == "PUNCT" and token.text in {",", ";", ":", "—"}:
            if current:
                clauses.append(Clause(" ".join(t.text for t in current).strip(",;: "), current_kind, connector, current))
            current = []
            current_kind = "continuation"
            connector = ""
            continue
        if lower in SUBORDINATORS and current:
            clauses.append(Clause(" ".join(t.text for t in current).strip(), current_kind, connector, current))
            current = [token]
            connector = lower
            current_kind = {
                "if": "conditional",
                "unless": "conditional",
                "when": "temporal_condition",
                "whenever": "temporal_condition",
                "because": "causal",
                "since": "causal",
                "although": "concessive",
                "though": "concessive",
                "while": "concessive",
                "whether": "interrogative",
            }.get(lower, "subordinate")
            continue
        current.append(token)
    if current:
        clauses.append(Clause(" ".join(t.text for t in current).strip(), current_kind, connector, current))
    return [c for c in clauses if c.text]


def parse(text: str) -> Document:
    sentences = segment_sentences(text)
    clauses: list[Clause] = []
    tokens: list[Token] = []
    for sentence in sentences:
        clauses.extend(split_clauses(sentence))
        tokens.extend(tokenize(sentence))
    lemmas = [lemmatize(t.lower) for t in tokens if t.is_word]
    return Document(text=text, sentences=sentences, clauses=clauses, tokens=tokens, lemmas=lemmas)


def detect_clause_kind(clause: str) -> str:
    first = clause.strip().split(" ", 1)[0].lower()
    return {
        "if": "conditional",
        "unless": "conditional",
        "when": "temporal_condition",
        "because": "causal",
        "since": "causal",
        "although": "concessive",
        "though": "concessive",
    }.get(first, "main")
