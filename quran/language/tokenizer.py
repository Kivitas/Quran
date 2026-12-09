"""Deterministic tokenizer with typed tokens."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

from .normalizer import is_arabic, normalize_arabic


class TokenKind(str, Enum):
    WORD = "WORD"
    NUMBER = "NUMBER"
    MONEY = "MONEY"
    DATE = "DATE"
    PUNCT = "PUNCT"
    SYMBOL = "SYMBOL"
    URL = "URL"
    EMAIL = "EMAIL"
    HASHTAG = "HASHTAG"
    ARABIC = "ARABIC"


@dataclass(frozen=True)
class Token:
    text: str
    kind: TokenKind
    start: int
    end: int
    raw: str = ""

    @property
    def lower(self) -> str:
        return self.text.lower()

    @property
    def is_word(self) -> bool:
        return self.kind in (TokenKind.WORD, TokenKind.ARABIC)

    @property
    def is_negator(self) -> bool:
        from .negation import NEGATION_CUES

        return self.lower in NEGATION_CUES or self.lower.endswith("n't")


_TOKEN_RE = re.compile(
    r"""
    (?P<url>https?://[^\s<>\"]+)
  | (?P<email>[\w.+-]+@[\w-]+\.[\w.-]+)
  | (?P<money>(?:[$€£]\s?\d+(?:[.,]\d+)*)|(?:\d+(?:[.,]\d+)*\s?(?:usd|eur|gbp|dollars?|euros?|pounds?|rupees?|ringgit)))
  | (?P<date>\b\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}\b|\b(?:19|20)\d{2}\b)
  | (?P<number>\d+(?:[.,]\d+)*%?)
  | (?P<arabic>[\u0600-\u06FF]+)
  | (?P<word>[A-Za-z]+(?:['’\-][A-Za-z]+)*)
  | (?P<hashtag>\#[A-Za-z0-9_]+)
  | (?P<punct>[.,;:!?()\[\]{}"“”…])
  | (?P<symbol>[^\s])
    """,
    re.VERBOSE,
)


def tokenize(text: str) -> list[Token]:
    """Tokenize text into typed tokens, preserving offsets."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    tokens: list[Token] = []
    for match in _TOKEN_RE.finditer(text):
        kind = TokenKind((match.lastgroup or "symbol").upper())
        raw = match.group(0)
        if kind is TokenKind.ARABIC:
            raw = normalize_arabic(raw)
        tokens.append(Token(raw, kind, match.start(), match.end(), raw))
    return tokens


def words(text: str) -> list[str]:
    return [t.lower for t in tokenize(text) if t.is_word]


def contractions(token: str) -> tuple[str, list[str]]:
    """Split a contraction into a base word and clitics (``don't`` -> ``do``, ``["not"]``)."""
    lower = token.lower().replace("’", "'")
    mapping = {
        "don't": ("do", ["not"]),
        "doesn't": ("does", ["not"]),
        "didn't": ("did", ["not"]),
        "isn't": ("is", ["not"]),
        "aren't": ("are", ["not"]),
        "wasn't": ("was", ["not"]),
        "weren't": ("were", ["not"]),
        "can't": ("can", ["not"]),
        "couldn't": ("could", ["not"]),
        "won't": ("will", ["not"]),
        "wouldn't": ("would", ["not"]),
        "shouldn't": ("should", ["not"]),
        "haven't": ("have", ["not"]),
        "hasn't": ("has", ["not"]),
        "hadn't": ("had", ["not"]),
        "mustn't": ("must", ["not"]),
        "it's": ("it", ["is"]),
        "i'm": ("i", ["am"]),
        "i've": ("i", ["have"]),
        "i'll": ("i", ["will"]),
        "i'd": ("i", ["would"]),
        "you're": ("you", ["are"]),
        "we're": ("we", ["are"]),
        "they're": ("they", ["are"]),
        "that's": ("that", ["is"]),
    }
    if lower in mapping:
        return mapping[lower]
    if "'" in lower:
        base, _, clitic = lower.partition("'")
        return base, [clitic]
    return lower, []


def is_question(text: str) -> bool:
    stripped = text.strip()
    if stripped.endswith("?"):
        return True
    first = stripped.split(" ", 1)[0].lower() if stripped else ""
    return first in {
        "is",
        "are",
        "can",
        "could",
        "may",
        "might",
        "do",
        "does",
        "did",
        "what",
        "why",
        "how",
        "when",
        "where",
        "which",
        "who",
        "would",
        "should",
        "am",
        "will",
    }


__all__ = ["Token", "TokenKind", "is_arabic", "is_question", "tokenize", "words", "contractions"]
