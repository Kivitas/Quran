"""Epistemic status and certainty arithmetic.

Religion is not a probability problem.  These values describe the *state of the
evidence inside the engine*, never the probability that a ruling is true.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class EpistemicStatus(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    UNKNOWN = "UNKNOWN"
    DISPUTED = "DISPUTED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


@dataclass(frozen=True)
class Certainty:
    """A bounded completeness score for a piece of reasoning."""

    score: float
    status: EpistemicStatus = EpistemicStatus.UNKNOWN
    basis: str = ""

    def __post_init__(self) -> None:
        if not 0.0 <= self.score <= 1.0:
            raise ValueError("Certainty score must lie in [0, 1]")

    @classmethod
    def unknown(cls, basis: str = "no evidence") -> Certainty:
        return cls(0.0, EpistemicStatus.UNKNOWN, basis)

    def combine(self, other: Certainty, weight: float = 0.5) -> Certainty:
        """Weighted mean of two evidence scores."""
        weight = min(max(weight, 0.0), 1.0)
        score = self.score * (1 - weight) + other.score * weight
        if self.status is EpistemicStatus.DISPUTED or other.status is EpistemicStatus.DISPUTED:
            status = EpistemicStatus.DISPUTED
        elif self.status is EpistemicStatus.CONTRADICTED or other.status is EpistemicStatus.CONTRADICTED:
            status = EpistemicStatus.CONTRADICTED
        elif self.status is EpistemicStatus.SUPPORTED and other.status is EpistemicStatus.SUPPORTED:
            status = EpistemicStatus.SUPPORTED
        else:
            status = EpistemicStatus.UNKNOWN
        return Certainty(round(score, 4), status, f"{self.basis}; {other.basis}".strip("; "))


def combine_epistemic(statuses: list[EpistemicStatus], quorum: float = 0.5) -> EpistemicStatus:
    if not statuses:
        return EpistemicStatus.UNKNOWN
    if EpistemicStatus.CONTRADICTED in statuses:
        return EpistemicStatus.CONTRADICTED
    if EpistemicStatus.DISPUTED in statuses:
        return EpistemicStatus.DISPUTED
    supported = sum(1 for s in statuses if s is EpistemicStatus.SUPPORTED)
    if supported / len(statuses) >= quorum:
        return EpistemicStatus.SUPPORTED
    if all(s is EpistemicStatus.NOT_APPLICABLE for s in statuses):
        return EpistemicStatus.NOT_APPLICABLE
    return EpistemicStatus.UNKNOWN
