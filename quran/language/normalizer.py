"""Text normalisation: Unicode, Arabic orthography, spelling variants, slang."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

#: Arabic diacritics (tashkeel) and Quranic annotation marks.
ARABIC_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u08D3-\u08FF]")

ARABIC_ALEF = re.compile(r"[\u0622\u0623\u0625\u0671]")
ARABIC_HAMZA = re.compile(r"[\u0624\u0626\u0621]")
ARABIC_TATWEEL = "\u0640"

#: Common informal / internet spellings mapped to standard forms.
SPELLING_VARIANTS: dict[str, str] = {
    "halal": "halal",
    "halaal": "halal",
    "hallal": "halal",
    "haram": "haram",
    "haraam": "haram",
    "harem": "haram",
    "hram": "haram",
    "riba": "riba",
    "ribaa": "riba",
    "usury": "riba",
    "zakaat": "zakat",
    "zakah": "zakat",
    "salaah": "salah",
    "salat": "salah",
    "namaz": "salah",
    "wudhu": "wudu",
    "wuzu": "wudu",
    "ghusal": "ghusl",
    "mashbooh": "mashbooh",
    "mashbuh": "mashbooh",
    "mushbooh": "mashbooh",
    "makrooh": "makruh",
    "mustahab": "mustahabb",
    "mandoob": "mandub",
    "madhhab": "madhhab",
    "madhab": "madhhab",
    "madthab": "madhhab",
    "qur'an": "quran",
    "qur’an": "quran",
    "koran": "quran",
    "sunnah": "sunnah",
    "sunna": "sunnah",
    "hadith": "hadith",
    "ahadith": "hadith",
    "hadeeth": "hadith",
}

#: Short forms common in chat input.
ABBREVIATIONS: dict[str, str] = {
    "u": "you",
    "ur": "your",
    "pls": "please",
    "plz": "please",
    "thx": "thanks",
    "btw": "by the way",
    "idk": "i do not know",
    "imo": "in my opinion",
    "imho": "in my humble opinion",
    "afaik": "as far as i know",
    "tbh": "to be honest",
    "ngl": "not going to lie",
    "smh": "shaking my head",
    "rn": "right now",
    "b4": "before",
    "2day": "today",
    "4": "for",
    "w/": "with",
    "w/o": "without",
    "cuz": "because",
    "coz": "because",
    "bcz": "because",
    "abt": "about",
    "msg": "message",
    "ai": "ai",
}

_SLANG = {
    "gonna": "going to",
    "wanna": "want to",
    "gotta": "got to",
    "kinda": "kind of",
    "sorta": "sort of",
    "ain't": "is not",
    "y'all": "you all",
    "dunno": "do not know",
    "lemme": "let me",
    "gimme": "give me",
}


@dataclass
class NormalizedText:
    original: str
    normalized: str
    language: str
    replacements: list[tuple[str, str]]


def strip_diacritics(text: str) -> str:
    """Remove combining marks while preserving Arabic letters."""
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def normalize_arabic(text: str) -> str:
    """Deterministic Arabic orthographic normalisation.

    * removes tashkeel and tatweel
    * unifies alef variants to bare alef
    * unifies alef maqsura to ya and ta marbuta to ha
    * normalises hamza carriers
    """
    text = ARABIC_DIACRITICS.sub("", text)
    text = text.replace(ARABIC_TATWEEL, "")
    text = ARABIC_ALEF.sub("\u0627", text)
    text = text.replace("\u0649", "\u064a").replace("\u0629", "\u0647")
    text = ARABIC_HAMZA.sub("\u0621", text)
    return text


def collapse_repeats(text: str, max_repeat: int = 2) -> str:
    """Collapse elongated letters used for emphasis (``sooooo`` -> ``soo``)."""
    return re.sub(rf"(.)\1{{{max_repeat},}}", lambda m: m.group(1) * max_repeat, text)


def expand_abbreviations(text: str) -> tuple[str, list[tuple[str, str]]]:
    replacements: list[tuple[str, str]] = []
    tokens = text.split()
    out: list[str] = []
    for token in tokens:
        lower = token.lower()
        stripped = lower.strip(".,!?;:()[]\"'")
        if stripped in ABBREVIATIONS:
            replacement = ABBREVIATIONS[stripped]
            out.append(token.lower().replace(stripped, replacement))
            replacements.append((stripped, replacement))
        elif lower in _SLANG:
            out.append(_SLANG[lower])
            replacements.append((lower, _SLANG[lower]))
        else:
            out.append(token)
    return " ".join(out), replacements


def normalize(text: str, language: str | None = None) -> NormalizedText:
    """Full normalisation pass used before tokenisation."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    text = unicodedata.normalize("NFKC", text)
    replacements: list[tuple[str, str]] = []
    # Smart quotes and dashes.
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2013", "-").replace("\u2014", "-").replace("\u00a0", " ")

    language = language or detect_language(text)
    if language == "ar" or re.search(r"[\u0600-\u06FF]", text):
        text = normalize_arabic(text)

    text = collapse_repeats(text)
    text, replacements = expand_abbreviations(text)

    # Normalise common transliterated spellings word by word.
    words = re.split(r"(\W+)", text)
    normalised_words: list[str] = []
    for word in words:
        key = word.lower()
        if key in SPELLING_VARIANTS:
            normalised_words.append(SPELLING_VARIANTS[key])
        else:
            normalised_words.append(word)
    text = "".join(normalised_words)
    text = re.sub(r"\s+", " ", text).strip()
    return NormalizedText(original=text, normalized=text.lower(), language=language, replacements=replacements)


# ---------------------------------------------------------------------------
# Deterministic language detection
# ---------------------------------------------------------------------------

_STOPWORDS: dict[str, set[str]] = {
    "en": {"the", "is", "it", "to", "and", "of", "can", "i", "you", "what", "this", "with", "for", "are", "permissible", "allowed", "haram", "halal"},
    "nl": {"de", "het", "een", "is", "ik", "jij", "mag", "van", "en", "niet", "wat", "dit", "met", "voor", "hoe", "haram", "halal"},
    "id": {"yang", "dan", "itu", "saya", "apakah", "boleh", "tidak", "untuk", "dengan", "halal", "haram", "ini", "adalah"},
    "ur": {"کیا", "ہے", "میں", "اور", "یہ", "کہ", "سے", "کو", "حلال", "حرام", "نہیں", "کرنا", "کی"},
}

_TRANSLITERATED_MARKERS = {
    "nl": {"mag", "niet", "het", "een", "van", "ik", "jij", "waarom", "toegestaan", "verboden"},
    "id": {"apakah", "boleh", "tidak", "yang", "dengan", "haram", "halal", "saya", "bisa"},
}


def detect_language(text: str) -> str:
    """Detect language using script and stopword evidence only."""
    if not text.strip():
        return "en"
    if re.search(r"[\u0600-\u06FF]", text):
        urdu_markers = {"کیا", "ہے", "میں", "نہیں", "کی", "کا", "سے", "کو", "اور", "یہ"}
        arabic_markers = {"هل", "ما", "هو", "في", "من", "على", "لا", "هذا", "هذه", "أنا", "حلال", "حرام"}
        words = set(re.findall(r"[\u0600-\u06FF]+", text))
        if len(words & urdu_markers) > len(words & arabic_markers):
            return "ur"
        return "ar"

    tokens = re.findall(r"[a-z']+", text.lower())
    if not tokens:
        return "en"
    scores = {lang: sum(1 for t in tokens if t in words) for lang, words in _STOPWORDS.items()}
    best = max(scores, key=lambda lang: (scores[lang], lang == "en"))
    if scores[best] == 0:
        for lang, markers in _TRANSLITERATED_MARKERS.items():
            if len(set(tokens) & markers) >= 2:
                return lang
        return "en"
    return best


def is_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text))
