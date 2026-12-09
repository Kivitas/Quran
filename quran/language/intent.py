"""Deterministic activity-mode classification.

The mode answers one question: *how does the described person relate to the
activity?*  It is the central defence against keyword matching, because the
same object appears in ``I eat pork``, ``I sell pork`` and ``I write about
pork`` with three different analyses.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum


class Role(str, Enum):
    ASKING = "asking"
    PERFORMING = "performing"
    DISCUSSING = "discussing"
    TEACHING = "teaching"
    SELLING = "selling"
    BUYING = "buying"
    MANUFACTURING = "manufacturing"
    FACILITATING = "facilitating"
    ENCOURAGING = "encouraging"
    PREVENTING = "preventing"
    DEPICTING = "depicting"
    RESEARCHING = "researching"
    OBSERVING = "observing"
    ACCIDENTAL = "accidental"
    COERCED = "coerced"
    OTHER_ACTOR = "other_actor"
    REPORTING = "reporting"
    NOT_DOING = "not_doing"
    UNSPECIFIED = "unspecified"


@dataclass(frozen=True)
class ModeEvidence:
    role: Role
    marker: str


# Ordered rules: earlier rules are more specific and win.
_MODE_RULES: tuple[tuple[Role, tuple[str, ...]], ...] = (
    (Role.COERCED, (
        r"\b(?:forced|coerced|compelled|under duress|had no choice|threatened|obliged)\b",
    )),
    (Role.ACCIDENTAL, (
        r"\b(?:accidentally|accident|by mistake|mistakenly|unknowingly|unintentionally|did not know|didn't know|without knowing)\b",
    )),
    (Role.REPORTING, (
        r"\b(?:i (?:was|have been) told|told me|i heard (?:that )?|someone (?:said|told me)|according to|my (?:friend|brother|sister|father|mother|colleague|teacher|imam|sheikh|shaykh) (?:says|said|told me|claims|argues|believes))\b",
        r"\b(?:says|said|claims|argues|states|reports) (?:that )?\w+ (?:is|are) (?:permissible|halal|haram|forbidden|allowed)",
    )),
    (Role.DISCUSSING, (
        r"\b(?:writing|write|wrote|authoring|drafting)\b.{0,20}\b(?:about|on|regarding)\b",
        r"\b(?:article|book|essay|blog|paper|thesis|report|post)\b.{0,15}\b(?:about|on|regarding)\b",
        r"\b(?:discussing|discuss|talking about|talk about|speaking about|explain(?:ing)?|explanation of|commentary on|debating)\b",
        r"\b(?:research(?:ing)?|studying|investigating)\b.{0,20}\b(?:why|whether|if|the ruling|its|the effects|the harms)\b",
    )),
    (Role.TEACHING, (
        r"\b(?:teaching|teach|educating|instructing|lecturing|tutoring)\b",
        r"\b(?:lessons?|class|course|seminar|curriculum)\b.{0,20}\b(?:about|on)\b",
    )),
    (Role.RESEARCHING, (
        r"\b(?:researching|research|investigating|investigation|studying|study|analysing|analyzing|examining|auditing)\b",
        r"\b(?:research|study|survey|analysis)\b.{0,20}\b(?:addiction|effects|harms?|prevalence|impact)\b",
    )),
    (Role.SELLING, (
        r"\b(?:selling|sell|sold|vend(?:ing)?|retail(?:ing)?|auction(?:ing)?|listing for sale)\b",
        r"\b(?:supplying|supplier|distributor|merchant|shopkeeper|store owner)\b",
    )),
    (Role.BUYING, (
        r"\b(?:buying|buy|bought|purchasing|purchase|acquiring|ordering)\b",
    )),
    (Role.MANUFACTURING, (
        r"\b(?:manufactur(?:ing|e)|produc(?:ing|e)|fabricat(?:ing|e)|assembl(?:ing|e)|processing)\b",
        r"\b(?:developing|building|creating|making|writing|programming|coding)\b.{0,25}\b(?:app|application|software|website|platform|script|tool|game|system|service)\b",
    )),
    (Role.ENCOURAGING, (
        r"\b(?:encouraging|encourage|promot(?:ing|e)|advertis(?:ing|e)|marketing|recommending|urging|inciting|glorifying)\b",
        r"\b(?:campaign|advert|ads?)\b.{0,20}\b(?:for|promoting)\b",
    )),
    (Role.PREVENTING, (
        r"\b(?:preventing|prevent|stopping|stop|campaigning against|fighting against|discouraging|discourage|discourages|warning (?:people )?against|prohibiting|banning)\b",
    )),
    (Role.FACILITATING, (
        r"\b(?:helping|help|facilitating|facilitate|enabling|enable|supporting|support|assisting|assist|providing (?:a )?(?:platform|service|infrastructure)|hosting)\b",
        r"\b(?:middleman|intermediary|payment processor|logistics)\b",
    )),
    (Role.OBSERVING, (
        r"\b(?:watching|watch|viewing|view|observing|observe|seeing|listening to|reading about|attending)\b",
    )),
    (Role.DEPICTING, (
        r"\b(?:fictional|fiction|novel|story|stories|screenplay|portraying|portrays|depicting|depicts|illustrating|imaginary)\b",
    )),
)


def classify_mode(text: str, *, question: bool = False, third_person: bool = False) -> ModeEvidence:
    """Classify how the actor relates to the activity."""
    lower = text.lower()

    for role, patterns in _MODE_RULES:
        for pattern in patterns:
            if re.search(pattern, lower):
                return ModeEvidence(role, pattern)

    if third_person:
        return ModeEvidence(Role.OTHER_ACTOR, "third-person subject")

    if re.search(r"\b(?:do not|don't|never|avoid|refrain from|stopped|quit|gave up)\b", lower):
        return ModeEvidence(Role.NOT_DOING, "avoidance marker")

    if question:
        return ModeEvidence(Role.ASKING, "interrogative with no activity marker")

    return ModeEvidence(Role.PERFORMING, "first-person declarative or imperative")


def activity_verbs(text: str) -> list[str]:
    """Extract candidate activity verbs, ignoring framing verbs."""
    from .lemmatizer import lemmatize
    from .tokenizer import tokenize

    framing = {"write", "writing", "read", "reading", "talk", "talking", "speak", "speaking", "explain", "explaining", "discuss", "discussing", "research", "researching", "study", "studying", "watch", "watching", "teach", "teaching"}
    verbs: list[str] = []
    for token in tokenize(text):
        if not token.is_word:
            continue
        lemma = lemmatize(token.lower)
        if lemma in framing:
            continue
        if lemma.endswith("ing") or lemma in {
            "eat", "drink", "sell", "buy", "make", "use", "work", "play", "listen", "invest",
            "gamble", "lie", "steal", "smoke", "pay", "own", "wear", "keep", "share", "post",
            "download", "install", "hack", "test", "trade", "fast", "pray", "donate", "travel",
            "drive", "develop", "build", "write", "consume", "serve", "purchase", "produce",
        }:
            verbs.append(lemma)
    return verbs


def is_intentional(text: str) -> bool | None:
    lower = text.lower()
    if re.search(r"\b(?:intentionally|deliberately|on purpose|knowingly|purposely|consciously)\b", lower):
        return True
    if re.search(r"\b(?:accidentally|by mistake|unintentionally|unknowingly|without knowing|did not know|didn't know)\b", lower):
        return False
    return None


def detect_actor(text: str) -> tuple[str, str]:
    """Return ``(actor, kind)`` where kind is self/other/unspecified."""
    lower = text.lower()
    if re.search(r"\b(?:my (?:friend|brother|sister|father|mother|son|daughter|colleague|boss|husband|wife|neighbour|neighbor)|he|she|they|someone|somebody|a (?:man|woman|person|scholar))\b", lower):
        return "other", "other"
    if re.search(r"\b(?:i|me|my|we|our|myself|ourselves)\b", lower):
        return "self", "self"
    return "", "unspecified"
