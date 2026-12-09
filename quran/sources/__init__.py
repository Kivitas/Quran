"""Evidence provenance and bundled reference registries."""

from __future__ import annotations

from . import hadith, institutional, quran, scholarly
from .citations import bibliography, citation, dedupe, inline_citations
from .provenance import (
    ProvenanceChain,
    ProvenanceLink,
    describe_evidence,
    evidence_verification_ratio,
    strongest_evidence,
)
from .references import Reference, ReferenceRegistry
from .scholarly import ScholarlyPosition

__all__ = [
    "ProvenanceChain",
    "ProvenanceLink",
    "Reference",
    "ReferenceRegistry",
    "ScholarlyPosition",
    "bibliography",
    "citation",
    "dedupe",
    "describe_evidence",
    "evidence_verification_ratio",
    "hadith",
    "inline_citations",
    "institutional",
    "quran",
    "scholarly",
    "strongest_evidence",
]
