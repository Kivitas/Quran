"""Bounded analogical reasoning (qiyas) with an explicit effective cause."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..types import Ruling


@dataclass(frozen=True)
class QiyasRequest:
    base_case: str
    base_ruling: Ruling
    new_case: str
    effective_cause: str
    cause_in_base: bool
    cause_in_new: bool
    conflicting_text: bool = False
    stronger_difference: str | None = None


@dataclass
class QiyasResult:
    applicable: bool
    ruling: Ruling | None
    rationale: str
    missing: list[str] = field(default_factory=list)
    confidence: float = 0.0

    def to_dict(self) -> dict[str, object]:
        return {
            "applicable": self.applicable,
            "ruling": self.ruling.value if self.ruling else None,
            "rationale": self.rationale,
            "missing": list(self.missing),
            "confidence": round(self.confidence, 3),
        }


class QiyasEngine:
    """Applies qiyas only when the effective cause is established in both cases."""

    def evaluate(self, request: QiyasRequest) -> QiyasResult:
        missing: list[str] = []
        if not request.effective_cause.strip():
            missing.append("effective_cause")
        if not request.cause_in_base:
            missing.append("cause_in_base")
        if not request.cause_in_new:
            missing.append("cause_in_new")
        if missing:
            return QiyasResult(
                applicable=False,
                ruling=None,
                rationale=(
                    "The effective cause is not established in both cases, so analogy would be "
                    "speculation rather than qiyas."
                ),
                missing=missing,
            )
        if request.conflicting_text:
            return QiyasResult(
                applicable=False,
                ruling=None,
                rationale="Explicit evidence overrides the analogy; qiyas is not applied.",
            )
        if request.stronger_difference:
            return QiyasResult(
                applicable=False,
                ruling=None,
                rationale=(
                    f"The new case differs in a legally relevant way ({request.stronger_difference}), "
                    "so the analogy is not valid."
                ),
            )
        return QiyasResult(
            applicable=True,
            ruling=request.base_ruling,
            rationale=(
                f"The effective cause '{request.effective_cause}' is present in both "
                f"'{request.base_case}' and '{request.new_case}', so the ruling transfers subject "
                "to the absence of a stronger difference."
            ),
            confidence=0.6,
        )
