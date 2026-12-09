"""Scope-aware negation detection."""

from __future__ import annotations

from dataclasses import dataclass, field

from .tokenizer import Token, tokenize

NEGATION_CUES: set[str] = {
    "not",
    "no",
    "never",
    "none",
    "nobody",
    "nothing",
    "neither",
    "nor",
    "without",
    "cannot",
    "can't",
    "don't",
    "doesn't",
    "didn't",
    "isn't",
    "aren't",
    "wasn't",
    "weren't",
    "won't",
    "wouldn't",
    "shouldn't",
    "couldn't",
    "haven't",
    "hasn't",
    "hadn't",
    "mustn't",
    "ain't",
    "forbidden",
    "prohibited",
    "impermissible",
    "disallowed",
    "unlawful",
    "not allowed",
}

NEGATION_PREFIXES = ("non-", "un-", "il-", "im-", "ir-")

#: Verbs that make the negation target the activity itself.
ACTION_VERBS = {
    "eat", "drink", "sell", "buy", "make", "write", "develop", "build", "use", "watch",
    "listen", "play", "read", "teach", "study", "work", "do", "wear", "keep", "share",
    "post", "download", "install", "trade", "gamble", "lie", "steal", "smoke", "pay",
    "accept", "support", "participate", "practice", "consume", "serve", "invest",
}

#: Predicates about the ruling itself.
RULING_WORDS = {"haram", "halal", "permissible", "allowed", "forbidden", "prohibited", "makruh", "wajib", "obligatory", "sin", "sinful", "lawful", "unlawful", "impermissible"}


@dataclass
class NegationInfo:
    negated: bool = False
    cue_count: int = 0
    cues: list[str] = field(default_factory=list)
    target: str = "unspecified"
    scope: list[str] = field(default_factory=list)
    double_negation: bool = False

    def to_dict(self) -> dict[str, object]:
        return {
            "negated": self.negated,
            "cues": list(self.cues),
            "target": self.target,
            "scope": list(self.scope),
            "double_negation": self.double_negation,
        }


def _cue_tokens(tokens: list[Token]) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for index, token in enumerate(tokens):
        lower = token.lower.replace("’", "'")
        if lower in NEGATION_CUES:
            found.append((index, lower))
        elif lower.endswith("n't"):
            found.append((index, lower))
        elif lower in {"cannot"}:
            found.append((index, lower))
    return found


def detect_negation(text: str) -> NegationInfo:
    """Detect negation and decide whether it targets an action or a ruling."""
    tokens = tokenize(text)
    cues = _cue_tokens(tokens)
    info = NegationInfo()
    if not cues:
        return info
    info.cue_count = len(cues)
    info.cues = [cue for _, cue in cues]
    info.negated = len(cues) % 2 == 1
    info.double_negation = len(cues) >= 2 and len(cues) % 2 == 0

    words = [t.lower for t in tokens]
    cue_positions = [i for i, _ in cues]
    first_cue = cue_positions[0]

    # Scope: the next 4 word tokens after the cue.
    scope_words: list[str] = []
    for token in tokens[first_cue + 1 : first_cue + 7]:
        if token.is_word:
            scope_words.append(token.lower)
    info.scope = scope_words

    ruling_target = any(word in RULING_WORDS for word in words)
    action_target = any(word in ACTION_VERBS for word in words[first_cue + 1 :])
    if ruling_target and not action_target:
        info.target = "ruling"
    elif action_target:
        info.target = "action"
    elif "told" in words or "said" in words:
        info.target = "attributed_instruction"
    else:
        info.target = "unspecified"
    return info


def is_negated_action(text: str) -> bool:
    info = detect_negation(text)
    return info.negated and info.target == "action"


def is_negated_ruling(text: str) -> bool:
    info = detect_negation(text)
    return info.negated and info.target in ("ruling", "attributed_instruction")


def cues_in_clause(clause: str) -> list[str]:
    return [cue for _, cue in _cue_tokens(tokenize(clause))]
