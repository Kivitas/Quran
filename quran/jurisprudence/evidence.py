"""Evidence resolution and verification bookkeeping."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..constants import SOURCE_TIERS
from ..exceptions import RuleValidationError
from ..sources import hadith, institutional, quran, scholarly
from ..sources.provenance import evidence_verification_ratio, strongest_evidence
from ..sources.references import ReferenceRegistry
from ..types import Evidence, EvidenceType


class EvidenceResolver:
    """Resolves evidence ids and inline evidence dictionaries."""

    def __init__(self) -> None:
        self.registry = ReferenceRegistry()
        for builder in (quran.build_registry, hadith.build_registry, institutional.build_registry, scholarly.build_registry):
            for reference in builder().all():
                self.registry.add(reference)

    def resolve(self, item: str | dict[str, Any] | Evidence) -> Evidence:
        if isinstance(item, Evidence):
            return item
        if isinstance(item, str):
            reference = self.registry.get(item)
            if reference is None:
                raise RuleValidationError(f"Unknown evidence reference {item!r}")
            return Evidence(
                type=reference.type,
                reference=reference.citation,
                verified=reference.verified,
                note=reference.summary,
                uri=reference.uri,
            )
        if isinstance(item, dict):
            try:
                evidence_type = EvidenceType.parse(item["type"])
                reference_text = str(item["reference"])
            except KeyError as exc:
                raise RuleValidationError(f"Evidence entry missing required key {exc.args[0]!r}") from exc
            return Evidence(
                type=evidence_type,
                reference=reference_text,
                verified=bool(item.get("verified", False)),
                note=str(item.get("note", "")),
                uri=item.get("uri"),
                school=item.get("school"),
            )
        raise RuleValidationError(f"Unsupported evidence entry: {item!r}")

    def resolve_many(self, items: list[Any]) -> tuple[Evidence, ...]:
        return tuple(self.resolve(item) for item in items)

    def lookup(self, ref_id: str):
        return self.registry.get(ref_id)

    def verified_ratio(self) -> float:
        return self.registry.verified_ratio()


@dataclass
class EvidenceBundle:
    evidence: list[Evidence] = field(default_factory=list)

    def add(self, item: Evidence) -> None:
        self.evidence.append(item)

    @property
    def verification_ratio(self) -> float:
        return evidence_verification_ratio(self.evidence)

    @property
    def strongest(self) -> Evidence | None:
        return strongest_evidence(self.evidence)

    @property
    def best_tier(self) -> float:
        strongest = self.strongest
        return SOURCE_TIERS.get(strongest.type.value, 0.0) if strongest else 0.0

    @property
    def all_verified(self) -> bool:
        return bool(self.evidence) and all(e.verified for e in self.evidence)

    def by_type(self, evidence_type: EvidenceType) -> list[Evidence]:
        return [e for e in self.evidence if e.type is evidence_type]

    def to_dict(self) -> dict[str, Any]:
        return {
            "count": len(self.evidence),
            "verified_ratio": round(self.verification_ratio, 4),
            "all_verified": self.all_verified,
            "evidence": [e.to_dict() for e in self.evidence],
        }
