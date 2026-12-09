"""Pronoun resolution against the scenario's salient participants."""

from __future__ import annotations

import re
from dataclasses import dataclass

PRONOUN_GROUPS = {
    "object": {"it", "its", "itself", "this", "that", "these", "those", "them", "they"},
    "self": {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves"},
    "other": {"he", "him", "his", "she", "her", "hers", "they", "them", "their", "theirs"},
    "addressee": {"you", "your", "yours", "yourself"},
}


@dataclass
class Resolution:
    pronoun: str
    antecedent: str | None
    group: str
    confidence: float = 0.5


def resolve_pronouns(text: str, *, object_hint: str | None, actor: str | None) -> list[Resolution]:
    """Resolve pronouns to the nearest compatible antecedent.

    Deterministic heuristic: object pronouns bind to the last mentioned object,
    person pronouns bind to the actor or to "another person" when the sentence
    contrasts first and third person.
    """
    resolutions: list[Resolution] = []
    for match in re.finditer(r"\b(it|its|this|that|them|they|he|she|his|her|their|him)\b", text.lower()):
        pronoun = match.group(1)
        group = next((g for g, members in PRONOUN_GROUPS.items() if pronoun in members), "object")
        antecedent = None
        confidence = 0.4
        if group == "object":
            antecedent = object_hint
            confidence = 0.8 if object_hint else 0.3
        elif group == "other":
            antecedent = actor if actor not in (None, "self") else ("another person" if actor == "self" else actor)
            confidence = 0.6
        elif group == "self":
            antecedent = "self"
            confidence = 0.9
        resolutions.append(Resolution(pronoun, antecedent, group, confidence))
    return resolutions


def pronoun_density(text: str) -> float:
    words = re.findall(r"[a-z']+", text.lower())
    if not words:
        return 0.0
    pronouns = sum(1 for w in words if any(w in members for members in PRONOUN_GROUPS.values()))
    return pronouns / len(words)
