"""Scholarly positions and school metadata (secondary evidence)."""

from __future__ import annotations

from dataclasses import dataclass

from ..types import EvidenceType
from .references import Reference, ReferenceRegistry


@dataclass(frozen=True)
class ScholarlyPosition:
    id: str
    school: str
    topic: str
    position: str
    source: str
    verified: bool = False


POSITIONS: tuple[ScholarlyPosition, ...] = (
    ScholarlyPosition(
        "pos_hanafi_gelatin",
        "hanafi",
        "food.gelatin",
        "Many later Hanafi authorities permitted gelatin derived from non-pork animals when transformation is established, while pork-derived gelatin remained prohibited.",
        "Classical and contemporary Hanafi fatwa literature (summary).",
        False,
    ),
    ScholarlyPosition(
        "pos_shafii_gelatin",
        "shafii",
        "food.gelatin",
        "Shafi'i discussions turn on whether industrial transformation (istihalah) purifies the substance; positions differ.",
        "Classical Shafi'i fiqh literature (summary).",
        False,
    ),
    ScholarlyPosition(
        "pos_hanbali_gelatin",
        "hanbali",
        "food.gelatin",
        "Hanbali authorities commonly require a verified halal source or accept transformation only in narrow cases.",
        "Classical Hanbali fiqh literature (summary).",
        False,
    ),
    ScholarlyPosition(
        "pos_jafari_gelatin",
        "jafari",
        "food.gelatin",
        "Ja'fari authorities generally require the animal to be slaughtered according to Islamic law; transformation debates are limited.",
        "Ja'fari fiqh literature (summary).",
        False,
    ),
    ScholarlyPosition(
        "pos_hanafi_insurance",
        "hanafi",
        "finance.insurance",
        "Conventional insurance is generally treated as containing prohibited uncertainty and riba; cooperative takaful is preferred.",
        "Contemporary Hanafi fatwa literature (summary).",
        False,
    ),
    ScholarlyPosition(
        "pos_maliki_music",
        "maliki",
        "entertainment.music",
        "Positions range from prohibition of instruments to permissibility of simple singing; the Maliki school records both.",
        "Classical Maliki literature (summary).",
        False,
    ),
)


def build_registry() -> ReferenceRegistry:
    registry = ReferenceRegistry()
    for position in POSITIONS:
        registry.add(
            Reference(
                id=position.id,
                type=EvidenceType.SCHOLARLY,
                citation=f"{position.school}: {position.source}",
                summary=position.position,
                verified=position.verified,
                note="Secondary summary of a school position; verify against primary works before relying on it.",
            )
        )
    return registry
