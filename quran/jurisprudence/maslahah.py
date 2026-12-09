"""Public-interest (maslahah) assessment across the maqasid dimensions."""

from __future__ import annotations

from dataclasses import dataclass, field

from .usul import PrincipleCategory  # noqa: F401  (re-exported context)

MAQASID = ("religion", "life", "intellect", "lineage", "property")
NECESSITY_LEVELS = ("daruriyyat", "hajiyyat", "tahsiniyyat")


@dataclass
class MaslahahAssessment:
    benefit: float
    harm: float
    dimensions: dict[str, float] = field(default_factory=dict)
    necessity: str = "hajiyyat"
    contradicts_text: bool = False
    notes: list[str] = field(default_factory=list)

    @property
    def net(self) -> float:
        return round(self.benefit - self.harm, 3)

    @property
    def applicable(self) -> bool:
        return not self.contradicts_text and self.net > 0 and self.necessity in NECESSITY_LEVELS

    def to_dict(self) -> dict[str, object]:
        return {
            "benefit": self.benefit,
            "harm": self.harm,
            "net": self.net,
            "dimensions": dict(self.dimensions),
            "necessity": self.necessity,
            "contradicts_text": self.contradicts_text,
            "applicable": self.applicable,
            "notes": list(self.notes),
        }


def assess_maslahah(
    benefit: float,
    harm: float,
    *,
    necessity: str = "hajiyyat",
    dimensions: dict[str, float] | None = None,
    contradicts_text: bool = False,
) -> MaslahahAssessment:
    """Assess a claimed public interest on bounded, explicit inputs."""
    notes: list[str] = []
    if not 0 <= benefit <= 1 or not 0 <= harm <= 1:
        raise ValueError("benefit and harm must lie in [0, 1]")
    if necessity not in NECESSITY_LEVELS:
        raise ValueError(f"Unknown necessity level {necessity!r}")
    dimensions = dimensions or {}
    for key in dimensions:
        if key not in MAQASID:
            raise ValueError(f"Unknown maqsad {key!r}; expected one of {', '.join(MAQASID)}")
    if contradicts_text:
        notes.append("The claimed interest contradicts explicit evidence and cannot be accepted.")
    if benefit <= harm:
        notes.append("The assessed harm equals or exceeds the benefit.")
    if necessity == "tahsiniyyat" and benefit < 0.5:
        notes.append("A merely embellishing interest cannot justify a significant harm.")
    return MaslahahAssessment(benefit, harm, dimensions, necessity, contradicts_text, notes)
