"""Version information, canonical madhhab identifiers and ruling metadata."""

from __future__ import annotations

from .types import Ruling

__version__ = "0.4.0"
ENGINE_NAME = "QURAN/PORK"
ENGINE_TAGLINE = "Predicate-Oriented Religious Knowledge"

#: Canonical madhhab identifiers understood by :class:`quran.PORK`.
MADHHABS: tuple[str, ...] = ("hanafi", "maliki", "shafii", "hanbali", "jafari")

#: Aliases accepted by ``set_madhhab`` and rule applicability metadata.
MADHHAB_ALIASES: dict[str, str] = {
    "hanafi": "hanafi",
    "hanafite": "hanafi",
    "maliki": "maliki",
    "malikite": "maliki",
    "shafii": "shafii",
    "shafi'i": "shafii",
    "shafi": "shafii",
    "shafei": "shafii",
    "hanbali": "hanbali",
    "hanbalite": "hanbali",
    "jafari": "jafari",
    "ja'fari": "jafari",
    "jafri": "jafari",
    "shia": "jafari",
    "sunni": "general",
    "general": "general",
    "all": "general",
}

#: Rulings that imply the act is permitted (subject to conditions).
PERMISSIVE_RULINGS: frozenset[Ruling] = frozenset(
    {Ruling.HALAL, Ruling.MUBAH, Ruling.MANDUB, Ruling.MUSTAHABB, Ruling.WAJIB, Ruling.FARD}
)

#: Rulings that imply the act is prohibited or discouraged.
RESTRICTIVE_RULINGS: frozenset[Ruling] = frozenset({Ruling.HARAM, Ruling.MAKRUH})

#: Rulings that do not resolve the question.
INDETERMINATE_RULINGS: frozenset[Ruling] = frozenset(
    {
        Ruling.DISPUTED,
        Ruling.MASHBOOH,
        Ruling.UNKNOWN,
        Ruling.INSUFFICIENT_INFORMATION,
        Ruling.NOT_APPLICABLE,
    }
)

#: Canonical short explanations for each classification.
RULING_DESCRIPTIONS: dict[Ruling, str] = {
    Ruling.HALAL: "Permitted; no blame attached to the act itself.",
    Ruling.HARAM: "Prohibited; the act is blameworthy and carries sin.",
    Ruling.WAJIB: "Obligatory; omitting it is blameworthy.",
    Ruling.FARD: "Obligatory and individually binding.",
    Ruling.MANDUB: "Recommended; reward for doing it, no blame for omitting.",
    Ruling.MUSTAHABB: "Recommended (synonym of mandub).",
    Ruling.MAKRUH: "Disliked; blame without the gravity of haram.",
    Ruling.MUBAH: "Neutral; neither reward nor blame.",
    Ruling.MASHBOOH: "Doubtful; the evidence or the object is not established.",
    Ruling.DISPUTED: "Recognised scholarly disagreement exists and is preserved.",
    Ruling.UNKNOWN: "The engine cannot classify the scenario.",
    Ruling.INSUFFICIENT_INFORMATION: "Necessary factual information is missing.",
    Ruling.NOT_APPLICABLE: "No blameworthy act is described in the scenario.",
}

#: Language codes with deterministic linguistic support.
SUPPORTED_LANGUAGES: tuple[str, ...] = ("en", "ar", "nl", "ur", "id")

#: Maximum input length in characters accepted by the pipeline.
MAX_INPUT_LENGTH = 20_000

#: Default evidence quality tiers (higher is stronger).
SOURCE_TIERS: dict[str, float] = {
    "QURAN": 1.0,
    "HADITH": 0.9,
    "IJMA": 0.85,
    "INSTITUTIONAL": 0.6,
    "QIYAS": 0.55,
    "CLASSICAL": 0.55,
    "SCHOLARLY": 0.5,
    "SCIENTIFIC": 0.45,
    "TECHNICAL": 0.4,
}
