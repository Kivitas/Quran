"""Alias-based entity recognition against the knowledge graph."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from ..types import EntityMention
from .lemmatizer import lemmatize
from .normalizer import normalize_arabic


class AliasProvider(Protocol):
    def aliases(self) -> Iterable[tuple[str, str]]: ...


@dataclass(frozen=True)
class AliasHit:
    alias: str
    node_id: str


class EntityRecognizer:
    """Longest-match alias recogniser with word-boundary safety."""

    def __init__(self, aliases: Iterable[tuple[str, str]], *, min_length: int = 3) -> None:
        self._aliases: dict[str, str] = {}
        for alias, node_id in aliases:
            key = alias.lower().strip()
            if len(key) >= min_length and key:
                self._aliases[key] = node_id
        self._sorted = sorted(self._aliases, key=lambda a: (-len(a), a))
        self._by_lemma = {lemmatize(a): node for a, node in self._aliases.items()}
        self._pattern_cache: dict[str, re.Pattern[str]] = {}

    def aliases(self) -> list[tuple[str, str]]:
        return [(alias, node) for alias, node in self._aliases.items()]

    def recognize(self, text: str) -> list[EntityMention]:
        lowered = text.lower()
        # Arabic: normalise and match directly against Arabic aliases.
        arabic_text = normalize_arabic(text) if re.search(r"[\u0600-\u06FF]", text) else ""
        lowered_for_match = lowered.replace("’", "'")
        mentions: dict[tuple[int, int], EntityMention] = {}
        taken: list[tuple[int, int]] = []

        for alias in self._sorted:
            for match in self._compiled(alias).finditer(lowered_for_match):
                span = (match.start(), match.end())
                if any(_overlaps(span, existing) for existing in taken):
                    continue
                taken.append(span)
                mentions[span] = EntityMention(
                    surface=text[match.start() : match.end()],
                    canonical=self._aliases[alias],
                    node_type="concept",
                    start=match.start(),
                    end=match.end(),
                    method="alias",
                )
                break
            else:
                if arabic_text:
                    for match in re.finditer(re.escape(alias), arabic_text):
                        span = (match.start(), match.end())
                        if any(_overlaps(span, existing) for existing in taken):
                            continue
                        taken.append(span)
                        mentions[span] = EntityMention(
                            surface=text[match.start() : match.end()],
                            canonical=self._aliases[alias],
                            start=match.start(),
                            end=match.end(),
                            method="arabic_alias",
                        )
                        break
        return [mentions[span] for span in sorted(mentions)]

    def _pattern(self, alias: str) -> str:
        escaped = re.escape(alias)
        if re.match(r"^[\w\- ]+$", alias):
            return r"(?<![A-Za-z0-9])" + escaped + r"(?![A-Za-z0-9])"
        return escaped

    def _compiled(self, alias: str) -> re.Pattern[str]:
        cached = self._pattern_cache.get(alias)
        if cached is None:
            cached = re.compile(self._pattern(alias))
            self._pattern_cache[alias] = cached
        return cached


def _overlaps(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return not (a[1] <= b[0] or b[1] <= a[0])


def canonical_entity(text: str, recognizer: EntityRecognizer) -> str | None:
    mentions = recognizer.recognize(text)
    return mentions[0].canonical if mentions else None
