"""Conditional-statement analysis producing logical frames."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..logic.expressions import Expr
from ..types import Condition

_CONDITION_START = re.compile(r"^\s*(if|unless|when|whenever|suppose|supposing|assuming|provided that|in case)\b", re.I)


@dataclass
class ConditionalFrame:
    text: str
    antecedent: str
    consequent: str
    kind: str = "if"

    def to_expression(self) -> Expr:
        """Represent the frame as ``antecedent -> consequent``.

        The antecedent and consequent are symbolic here; concrete predicates are
        supplied by the analyser once entities are known.
        """
        from ..logic.expressions import IMPLIES, Predicate

        return IMPLIES(Predicate("scenario_condition", self.antecedent), Predicate("scenario_consequence", self.consequent))


@dataclass
class ConditionalAnalysis:
    frames: list[ConditionalFrame] = field(default_factory=list)
    conditions: list[Condition] = field(default_factory=list)

    @property
    def has_conditionals(self) -> bool:
        return bool(self.frames)


def _split(text: str) -> tuple[str, str, str]:
    lower = text.lower()
    match = re.search(r"\b(if|unless|when|whenever|suppose|supposing|assuming)\b", lower)
    if not match:
        if "," in text:
            left, right = text.split(",", 1)
            return "if", left.strip(), right.strip()
        return "if", "", text
    kind = match.group(1)
    rest = text[match.end() :].strip()
    comma_parts = rest.split(",", 1)
    if len(comma_parts) == 2:
        return kind, comma_parts[0].strip(), comma_parts[1].strip()
    if " then " in rest.lower():
        left, _, right = rest.partition(" then ")
        return kind, left.strip(), right.strip()
    # No comma: split at the first main-clause marker.
    for marker in (" can ", " may ", " should ", " is ", " does ", " do ", " would "):
        if marker in rest.lower():
            index = rest.lower().index(marker)
            return kind, rest[:index].strip(), rest[index:].strip()
    return kind, rest.strip(), ""


def analyze_conditions(text: str, clauses: list[str] | None = None) -> ConditionalAnalysis:
    analysis = ConditionalAnalysis()
    candidates = list(clauses or [])
    if not candidates or not any(_CONDITION_START.match(c) for c in candidates):
        candidates = [text]

    for candidate in candidates:
        if not _CONDITION_START.match(candidate) and "," not in candidate:
            continue
        kind, antecedent, consequent = _split(candidate)
        if not antecedent:
            continue
        frame = ConditionalFrame(candidate.strip(), antecedent, consequent, kind)
        analysis.frames.append(frame)
        analysis.conditions.append(
            Condition(kind="unless" if kind == "unless" else "if", text=candidate.strip(), antecedent=antecedent, consequent=consequent)
        )

    # "If X, can I Y?" style: the question clause is the consequent.
    if not analysis.frames:
        for clause in candidates:
            if _CONDITION_START.match(clause):
                kind, antecedent, consequent = _split(clause)
                analysis.frames.append(ConditionalFrame(clause, antecedent, consequent, kind))
    return analysis


def hypothetical_markers(text: str) -> list[str]:
    lower = text.lower()
    markers = []
    for marker in ("what if", "suppose", "supposing", "hypothetically", "in theory", "would it be", "if i were", "imagine"):
        if marker in lower:
            markers.append(marker)
    return markers


def is_hypothetical(text: str) -> bool:
    lower = text.lower()
    if hypothetical_markers(text):
        return True
    if re.search(r"\bif i (?:were|had|could|would)\b", lower):
        return True
    return False
