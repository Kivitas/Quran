"""Extensible multilingual term mapping.

Support is deliberately limited to *lexical* mapping plus Arabic orthographic
normalisation.  The engine does not claim grammatical understanding of languages
beyond the tested patterns, and it records the detected language in every result.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .normalizer import detect_language, normalize_arabic

#: Canonical English concept ids keyed by surface term per language.
TERMS: dict[str, dict[str, str]] = {
    "ar": {
        "ربا": "riba",
        "خمر": "alcohol",
        "خنزير": "pork",
        "لحم خنزير": "pork",
        "ميسر": "gambling",
        "قمار": "gambling",
        "حلال": "halal",
        "حرام": "haram",
        "صلاة": "salah",
        "زكاة": "zakat",
        "صوم": "fasting",
        "حج": "hajj",
        "وضوء": "wudu",
        "غسل": "ghusl",
        "طهارة": "taharah",
        "ذبائح": "slaughter",
        "تأمين": "insurance",
        "بنك": "bank",
        "مال": "wealth",
        "كسب": "earning",
        "غيبة": "backbiting",
        "نميمة": "gossip",
        "كذب": "lying",
        "سرقة": "theft",
        "موسيقى": "music",
        "زواج": "marriage",
        "طلاق": "divorce",
    },
    "nl": {
        "halal": "halal",
        "haram": "haram",
        "varkensvlees": "pork",
        "alcohol": "alcohol",
        "riba": "riba",
        "rente": "interest",
        "bank": "bank",
        "hypotheek": "mortgage",
        "verzekering": "insurance",
        "gokken": "gambling",
        "muziek": "music",
        "huwelijk": "marriage",
        "scheiding": "divorce",
        "werk": "employment",
        "salaris": "salary",
        "belasting": "tax",
        "lied": "song",
        "gelatine": "gelatin",
    },
    "id": {
        "halal": "halal",
        "haram": "haram",
        "babi": "pork",
        "alkohol": "alcohol",
        "riba": "riba",
        "bunga": "interest",
        "bank": "bank",
        "asuransi": "insurance",
        "judi": "gambling",
        "musik": "music",
        "pernikahan": "marriage",
        "perceraian": "divorce",
        "pekerjaan": "employment",
        "pajak": "tax",
        "gelatin": "gelatin",
        "daging": "meat",
    },
    "ur": {
        "حلال": "halal",
        "حرام": "haram",
        "سور": "pork",
        "شراب": "alcohol",
        "سود": "riba",
        "بینک": "bank",
        "جوا": "gambling",
        "موسیقی": "music",
        "شادی": "marriage",
        "طلاق": "divorce",
        "نوکری": "employment",
        "ٹیکس": "tax",
        "جیلٹن": "gelatin",
    },
}

TRANSLITERATION = {
    "ribā": "riba",
    "ribaa": "riba",
    "ribah": "riba",
    "halāl": "halal",
    "harām": "haram",
    "makrūh": "makruh",
    "mustaḥabb": "mustahabb",
    "ṣalāh": "salah",
    "zakāh": "zakat",
    "ghībah": "backbiting",
    "maysir": "gambling",
    "khamr": "alcohol",
    "dharūrah": "darurah",
    "maṣlaḥah": "maslahah",
    "ʿurf": "urf",
}


@dataclass
class MultilingualAnalysis:
    language: str
    replacements: list[tuple[str, str]]
    canonical_terms: list[str]

    def to_dict(self) -> dict[str, object]:
        return {
            "language": self.language,
            "replacements": [list(r) for r in self.replacements],
            "canonical_terms": list(self.canonical_terms),
        }


def canonicalize_terms(text: str, language: str | None = None) -> MultilingualAnalysis:
    language = language or detect_language(text)
    mapping = TERMS.get(language, {})
    replacements: list[tuple[str, str]] = []
    canonical: list[str] = []

    working = normalize_arabic(text) if language in {"ar", "ur"} else text
    lowered = working.lower()

    # Longest terms first to avoid partial replacement.
    for term in sorted(mapping, key=len, reverse=True):
        key = normalize_arabic(term) if language in {"ar", "ur"} else term.lower()
        if key and key in lowered:
            lowered = lowered.replace(key, f" {mapping[term]} ")
            replacements.append((term, mapping[term]))
            canonical.append(mapping[term])

    for source, target in TRANSLITERATION.items():
        if source in lowered:
            lowered = lowered.replace(source, target)
            replacements.append((source, target))
            canonical.append(target)

    lowered = re.sub(r"\s+", " ", lowered).strip()
    return MultilingualAnalysis(language=language, replacements=replacements, canonical_terms=sorted(set(canonical)))


def supported_languages() -> tuple[str, ...]:
    return ("en",) + tuple(sorted(TERMS))


def capabilities() -> dict[str, str]:
    return {
        "en": "Tokenisation, negation, conditionals, mode classification, entity recognition.",
        "ar": "Orthographic normalisation, diacritic removal, light stemming, lexical term mapping.",
        "nl": "Lexical term mapping only.",
        "id": "Lexical term mapping only.",
        "ur": "Script detection, Arabic-script normalisation, lexical term mapping only.",
    }
