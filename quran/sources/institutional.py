"""Institutional standards and certification-body references.

Institutional standards are *not* religious evidence.  They are recorded with
their own tier and must never be rendered as scripture.
"""

from __future__ import annotations

from ..types import EvidenceType
from .references import Reference, ReferenceRegistry

INSTITUTIONS: tuple[tuple[str, str, str, str, bool], ...] = (
    (
        "inst_iifa",
        "International Islamic Fiqh Academy (IIFA/OIC)",
        "Collective resolutions on contemporary issues including finance, food and technology.",
        "https://iifa-aifi.org/en/",
        False,
    ),
    (
        "inst_smiic",
        "Standards and Metrology Institute for Islamic Countries (SMIIC)",
        "Intergovernmental halal standards (OIC/SMIIC series) covering food, cosmetics and services.",
        "https://www.smiic.org/en/",
        False,
    ),
    (
        "inst_hqc",
        "Halal Quality Control (HQC)",
        "European halal certification standards and audit procedures.",
        "https://hqc.eu/en/halal_standards",
        False,
    ),
    (
        "inst_halal_nl",
        "Halal Netherlands (en.halal.nl)",
        "Dutch halal certification information.",
        "https://en.halal.nl/",
        False,
    ),
    (
        "inst_isa",
        "ISA Halal",
        "Halal certification body information.",
        "https://www.isahalal.com/",
        False,
    ),
)


def build_registry() -> ReferenceRegistry:
    registry = ReferenceRegistry()
    for ref_id, citation, summary, uri, verified in INSTITUTIONS:
        registry.add(
            Reference(
                id=ref_id,
                type=EvidenceType.INSTITUTIONAL,
                citation=citation,
                summary=summary,
                verified=verified,
                note="Referenced as an institutional standard, not as primary religious evidence.",
                uri=uri,
            )
        )
    return registry
