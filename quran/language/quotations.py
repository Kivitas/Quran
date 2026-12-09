"""Quotation and attribution extraction.

A quoted claim is never attributed to the user.  The engine records who said
it and evaluates the *act of reporting* separately from the quoted content.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from ..types import QuotedClaim

_QUOTE_RE = re.compile(r"[\"“”]([^\"“”]{3,400})[\"“”]|‘([^‘’]{3,400})’|'([^']{3,400})'")

_ATTRIBUTION_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\baccording to (?:the )?(?P<who>[\w\- ]{2,40}?)(?:,|\.|$|\s(?:it|this|that|ruling|fatwa))", "according_to"),
    (r"\b(?P<who>[\w\- ]{2,40}?)\s+(?:says|said|claims|claimed|argues|argued|states|stated|reports|reported|believes|ruled|thinks)\b", "reported_speech"),
    (r"\b(?:i (?:was|have been) told|someone told me|a friend told me|they told me|i heard)\b", "hearsay"),
    (r"\b(?:the )?(?:scholar|sheikh|shaykh|imam|mufti|teacher|professor|friend|colleague|my (?:friend|brother|sister|father|mother))\s+(?:says|said|told me|claims|argues|ruled)\b", "attributed_claim"),
    (r"\b(?:fatwa|ruling|verdict)\s+(?:of|by)\b", "fatwa_attribution"),
)

_ATTRIBUTION_VERBS = re.compile(
    r"\b(says?|said|told|claims?|claimed|argues?|argued|states?|stated|reports?|reported|believes?|believed|thinks?|thought|according to|ruled|fatwa)\b",
    re.I,
)


@dataclass
class QuotationAnalysis:
    claims: list[QuotedClaim]
    has_quotation: bool

    def to_dict(self) -> dict[str, object]:
        return {"claims": [c.to_dict() for c in self.claims], "has_quotation": self.has_quotation}


def extract_quotations(text: str) -> QuotationAnalysis:
    claims: list[QuotedClaim] = []
    for match in _QUOTE_RE.finditer(text):
        quoted = next((g for g in match.groups() if g), "").strip()
        if not quoted:
            continue
        prefix = text[: match.start()].strip()
        attribution = _attribution_before(prefix)
        claims.append(QuotedClaim(text=quoted, attribution=attribution or "quoted text", speaker="third_party"))

    if not claims:
        for pattern, kind in _ATTRIBUTION_PATTERNS:
            for match in re.finditer(pattern, text, re.I):
                who = match.groupdict().get("who") or match.group(0)
                claims.append(
                    QuotedClaim(
                        text=match.group(0).strip(),
                        attribution=f"{kind}: {who.strip()}",
                        speaker="third_party",
                    )
                )
    # A report that someone said something without quotation marks.
    if not claims:
        reported = _ATTRIBUTION_VERBS.search(text)
        if reported and reported.group(1).lower() not in {"said"}:
            claims.append(QuotedClaim(text=text.strip(), attribution="reported speech", speaker="third_party"))
    return QuotationAnalysis(claims=claims, has_quotation=bool(claims))


def _attribution_before(prefix: str) -> str:
    match = _ATTRIBUTION_VERBS.search(prefix)
    if not match:
        return "quotation"
    start = max(0, match.start() - 40)
    return prefix[start:].strip()


def strip_quoted(text: str) -> str:
    """Remove quoted spans, so quoted content is not read as the user's claim."""
    return _QUOTE_RE.sub(" ", text)
