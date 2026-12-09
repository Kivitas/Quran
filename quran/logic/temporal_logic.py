"""Temporal relations (an Allen-style interval algebra subset)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TemporalRelation(str, Enum):
    BEFORE = "BEFORE"
    AFTER = "AFTER"
    MEETS = "MEETS"
    OVERLAPS = "OVERLAPS"
    DURING = "DURING"
    STARTS = "STARTS"
    FINISHES = "FINISHES"
    EQUALS = "EQUALS"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Interval:
    start: float
    end: float

    def __post_init__(self) -> None:
        if self.end < self.start:
            raise ValueError("Interval end precedes start")

    def relation_to(self, other: Interval) -> TemporalRelation:
        if self == other:
            return TemporalRelation.EQUALS
        if self.end < other.start:
            return TemporalRelation.BEFORE
        if self.start > other.end:
            return TemporalRelation.AFTER
        if self.end == other.start:
            return TemporalRelation.MEETS
        if self.start == other.start and self.end < other.end:
            return TemporalRelation.STARTS
        if self.end == other.end and self.start > other.start:
            return TemporalRelation.FINISHES
        if self.start > other.start and self.end < other.end:
            return TemporalRelation.DURING
        if self.start < other.start and self.end > other.end:
            return TemporalRelation.OVERLAPS
        return TemporalRelation.OVERLAPS


ALLEN_RELATIONS = tuple(TemporalRelation)


def temporal_relation(start_a: float, end_a: float, start_b: float, end_b: float) -> TemporalRelation:
    return Interval(start_a, end_a).relation_to(Interval(start_b, end_b))


@dataclass(frozen=True)
class TemporalProfile:
    tense: str = "unspecified"
    repetition: bool = False
    completed: bool = False
    ongoing: bool = False
    hypothetical: bool = False

    def describe(self) -> str:
        parts = [self.tense]
        if self.repetition:
            parts.append("repeated")
        if self.completed:
            parts.append("completed")
        if self.ongoing:
            parts.append("ongoing")
        if self.hypothetical:
            parts.append("hypothetical")
        return ", ".join(parts)
