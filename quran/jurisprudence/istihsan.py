"""Constrained juridical preference (istihsan).

The engine never invents an istihsan; it reports whether the conditions for the
method are met and leaves the ruling to the sourced rule base.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class IstihsanRequest:
    textual_rule: str
    hardship: bool
    supporting_consideration: str
    explicit_text_contradicted: bool = False


@dataclass
class IstihsanAssessment:
    applicable: bool
    rationale: str
    missing: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {"applicable": self.applicable, "rationale": self.rationale, "missing": list(self.missing)}


def assess_istihsan(request: IstihsanRequest) -> IstihsanAssessment:
    if request.explicit_text_contradicted:
        return IstihsanAssessment(
            False,
            "Istihsan cannot set aside an explicit text; the preference is rejected.",
        )
    missing = []
    if not request.textual_rule.strip():
        missing.append("textual_rule")
    if not request.supporting_consideration.strip():
        missing.append("supporting_consideration")
    if not request.hardship:
        missing.append("hardship")
    if missing:
        return IstihsanAssessment(
            False,
            "A recognised hardship and a stronger supporting consideration are both required.",
            missing,
        )
    return IstihsanAssessment(
        True,
        "A specific hardship and a stronger textual or public-interest consideration are both present; "
        "the preference is methodologically available, subject to the school's criteria.",
    )
