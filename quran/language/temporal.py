"""Temporal context extraction."""

from __future__ import annotations

import re
from dataclasses import dataclass

from ..logic.temporal_logic import TemporalProfile

PAST_MARKERS = {"yesterday", "last", "ago", "previously", "before", "used to", "once", "then", "already", "formerly"}
PRESENT_MARKERS = {"now", "currently", "today", "right now", "at the moment", "still", "always", "usually", "normally"}
FUTURE_MARKERS = {"tomorrow", "next", "will", "going to", "plan", "intend", "soon", "later", "would", "someday"}
REPETITION_MARKERS = {"every day", "daily", "weekly", "monthly", "always", "often", "sometimes", "regularly", "repeatedly", "habitually", "occasionally", "never"}
COMPLETION_MARKERS = {"finished", "completed", "done", "already", "have eaten", "have drunk", "have done"}
ONGOING_MARKERS = {"currently", "right now", "at the moment", "in the middle of", "ongoing", "still"}

_TENSE_PATTERNS = (
    ("past", re.compile(r"\b(?:was|were|did|had|used to|yesterday|last (?:week|month|year|night)|ago|previously)\b")),
    ("future", re.compile(r"\b(?:will|shall|going to|plan to|intend to|tomorrow|next (?:week|month|year)|would|someday)\b")),
    ("present", re.compile(r"\b(?:am|is|are|do|does|currently|now|today|always|usually|normally)\b")),
)


@dataclass
class TemporalAnalysis:
    profile: TemporalProfile
    markers: list[str]

    def describe(self) -> str:
        return self.profile.describe()


def analyze_temporal(text: str) -> TemporalAnalysis:
    lower = text.lower()
    markers: list[str] = []
    tense = "unspecified"
    for name, pattern in _TENSE_PATTERNS:
        if pattern.search(lower):
            tense = name
            markers.extend(m.group(0) for m in pattern.finditer(lower))
            break
    repetition = any(marker in lower for marker in REPETITION_MARKERS)
    completed = any(marker in lower for marker in COMPLETION_MARKERS)
    ongoing = any(marker in lower for marker in ONGOING_MARKERS)
    hypothetical = bool(re.search(r"\b(?:would|could|if|suppose|hypothetically|imagine)\b", lower))
    if completed and tense == "unspecified":
        tense = "past"
    profile = TemporalProfile(
        tense=tense,
        repetition=repetition,
        completed=completed,
        ongoing=ongoing,
        hypothetical=hypothetical,
    )
    return TemporalAnalysis(profile, sorted(set(markers)))


@dataclass(frozen=True)
class TimeReference:
    kind: str
    text: str


def extract_time_references(text: str) -> list[TimeReference]:
    refs: list[TimeReference] = []
    for match in re.finditer(
        r"\b(?:yesterday|today|tomorrow|last (?:week|month|year|night)|next (?:week|month|year)|"
        r"\d{1,2}:\d{2}|\d{1,2}\s?(?:am|pm)|every (?:day|week|month|year)|"
        r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b",
        text,
        re.I,
    ):
        refs.append(TimeReference(kind="absolute_or_recurring", text=match.group(0)))
    return refs
