"""Custom (urf) validation for undefined terms and practices."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class UrfRequest:
    practice: str
    widespread: bool
    preexisting_at_contract: bool = True
    contradicts_explicit_text: bool = False
    ambiguous_term: bool = False


@dataclass
class UrfAssessment:
    applicable: bool
    rationale: str
    conditions_missing: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "applicable": self.applicable,
            "rationale": self.rationale,
            "conditions_missing": list(self.conditions_missing),
        }


def assess_urf(request: UrfRequest) -> UrfAssessment:
    missing = []
    if request.contradicts_explicit_text:
        return UrfAssessment(
            False,
            "Custom cannot establish what explicit evidence prohibits or prohibit what it permits.",
            ["not_contradicting_text"],
        )
    if not request.practice.strip():
        missing.append("practice")
    if not request.widespread:
        missing.append("widespread")
    if not request.preexisting_at_contract:
        missing.append("preexisting_at_contract")
    if missing:
        return UrfAssessment(
            False,
            "The practice is not established as widespread custom relevant to the transaction.",
            missing,
        )
    if request.ambiguous_term:
        rationale = (
            "The term is undefined in the contract and an established, non-contradictory custom "
            "determines its meaning."
        )
    else:
        rationale = (
            "The practice is widespread and non-contradictory; it may inform interpretation, but it "
            "does not create a ruling by itself."
        )
    return UrfAssessment(True, rationale)
