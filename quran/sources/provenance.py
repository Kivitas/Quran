"""Provenance chains: every conclusion traces back to rules and evidence."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..types import Evidence


@dataclass(frozen=True)
class ProvenanceLink:
    kind: str
    identifier: str
    detail: str = ""


@dataclass
class ProvenanceChain:
    root: str
    links: list[ProvenanceLink] = field(default_factory=list)

    def add(self, kind: str, identifier: str, detail: str = "") -> None:
        self.links.append(ProvenanceLink(kind, identifier, detail))

    def extend(self, other: ProvenanceChain) -> None:
        self.links.extend(other.links)

    def to_dict(self) -> dict[str, object]:
        return {
            "root": self.root,
            "links": [
                {"kind": link.kind, "identifier": link.identifier, "detail": link.detail}
                for link in self.links
            ],
        }

    def describe(self) -> str:
        parts = [self.root] + [f"{link.kind}:{link.identifier}" for link in self.links]
        return " -> ".join(parts)


def evidence_verification_ratio(evidence: list[Evidence]) -> float:
    if not evidence:
        return 0.0
    return sum(1 for item in evidence if item.verified) / len(evidence)


def strongest_evidence(evidence: list[Evidence]) -> Evidence | None:
    from ..constants import SOURCE_TIERS

    if not evidence:
        return None
    return max(evidence, key=lambda e: (SOURCE_TIERS.get(e.type.value, 0.0), e.verified))


def describe_evidence(evidence: Evidence) -> str:
    status = "verified" if evidence.verified else "UNVERIFIED"
    return f"[{evidence.type.value}/{status}] {evidence.reference}"
