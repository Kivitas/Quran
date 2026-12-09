"""Necessity (darurah): narrow, measured, evidence-bound exceptions."""

from __future__ import annotations

from dataclasses import dataclass, field

PROTECTED_INTERESTS = ("life", "limb", "religion", "intellect", "lineage", "property")


@dataclass(frozen=True)
class NecessityRequest:
    interest: str
    severity: str = "moderate"  # mild | moderate | severe | critical
    imminent: bool = False
    alternative_available: bool = True
    minimal_use: bool = False
    proportionality: bool = False
    temporary: bool = True


@dataclass
class NecessityAssessment:
    permitted: bool
    rationale: str
    conditions_met: list[str] = field(default_factory=list)
    conditions_missing: list[str] = field(default_factory=list)
    scope: str = "none"

    def to_dict(self) -> dict[str, object]:
        return {
            "permitted": self.permitted,
            "rationale": self.rationale,
            "conditions_met": list(self.conditions_met),
            "conditions_missing": list(self.conditions_missing),
            "scope": self.scope,
        }


SEVERITY_RANK = {"mild": 1, "moderate": 2, "severe": 3, "critical": 4}


def assess_necessity(request: NecessityRequest) -> NecessityAssessment:
    met: list[str] = []
    missing: list[str] = []

    if request.interest not in PROTECTED_INTERESTS:
        return NecessityAssessment(
            False,
            f"Unknown protected interest {request.interest!r}; necessity cannot be assessed.",
            scope="none",
        )
    if SEVERITY_RANK.get(request.severity, 0) >= 3:
        met.append("serious_threat")
    else:
        missing.append("serious_threat")
    if request.imminent:
        met.append("imminence")
    else:
        missing.append("imminence")
    if not request.alternative_available:
        met.append("no_alternative")
    else:
        missing.append("no_alternative")
    if request.minimal_use:
        met.append("minimality")
    else:
        missing.append("minimality")
    if request.proportionality:
        met.append("proportionality")
    else:
        missing.append("proportionality")
    if request.temporary:
        met.append("temporariness")
    else:
        missing.append("temporariness")

    permitted = not missing
    if permitted:
        rationale = (
            f"A {request.severity} threat to {request.interest} is imminent, no permissible "
            "alternative exists, and the use is minimal, proportionate and temporary."
        )
        scope = f"limited to what is necessary to protect {request.interest}"
    else:
        rationale = (
            "Necessity is not established because the following conditions are unmet: "
            + ", ".join(missing)
            + ". The general prohibition therefore remains in force."
        )
        scope = "none"
    return NecessityAssessment(permitted, rationale, met, missing, scope)
