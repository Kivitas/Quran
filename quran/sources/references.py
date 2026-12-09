"""Reference registry with provenance tiers."""

from __future__ import annotations

from dataclasses import dataclass

from ..constants import SOURCE_TIERS
from ..types import EvidenceType


@dataclass(frozen=True)
class Reference:
    id: str
    type: EvidenceType
    citation: str
    summary: str
    verified: bool = False
    note: str = ""
    uri: str | None = None

    @property
    def tier(self) -> float:
        return SOURCE_TIERS.get(self.type.value, 0.5)

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "type": self.type.value,
            "citation": self.citation,
            "summary": self.summary,
            "verified": self.verified,
            "note": self.note,
            "uri": self.uri,
            "tier": self.tier,
        }


class ReferenceRegistry:
    def __init__(self) -> None:
        self._refs: dict[str, Reference] = {}

    def add(self, reference: Reference) -> None:
        if reference.id in self._refs:
            raise ValueError(f"Duplicate reference id {reference.id!r}")
        self._refs[reference.id] = reference

    def get(self, ref_id: str) -> Reference | None:
        return self._refs.get(ref_id)

    def all(self) -> list[Reference]:
        return [self._refs[k] for k in sorted(self._refs)]

    def by_type(self, evidence_type: EvidenceType) -> list[Reference]:
        return [r for r in self.all() if r.type is evidence_type]

    def verified_ratio(self) -> float:
        refs = self.all()
        if not refs:
            return 0.0
        return sum(1 for r in refs if r.verified) / len(refs)

    def extend(self, references: list[Reference]) -> None:
        for reference in references:
            self.add(reference)
