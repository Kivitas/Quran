"""Usul al-fiqh principles as bounded applicability checks.

Implementing a function named ``qiyas`` does not make the software a jurist.
Each principle here therefore declares the facts it needs, returns
``INSUFFICIENT`` when they are absent, and documents its limits.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class PrincipleCategory(str, Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    INTERPRETIVE = "interpretive"


class AssessmentStatus(str, Enum):
    APPLIED = "APPLIED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    INSUFFICIENT = "INSUFFICIENT"


@dataclass(frozen=True)
class Principle:
    id: str
    name: str
    arabic: str
    category: PrincipleCategory
    summary: str
    requires: tuple[str, ...] = ()
    limitations: str = ""

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "name": self.name,
            "arabic": self.arabic,
            "category": self.category.value,
            "summary": self.summary,
            "requires": list(self.requires),
            "limitations": self.limitations,
        }


@dataclass
class PrincipleAssessment:
    principle: str
    status: AssessmentStatus
    missing: list[str] = field(default_factory=list)
    note: str = ""

    def to_dict(self) -> dict[str, object]:
        return {
            "principle": self.principle,
            "status": self.status.value,
            "missing": list(self.missing),
            "note": self.note,
        }


PRINCIPLES: tuple[Principle, ...] = (
    Principle(
        "quran",
        "Quranic evidence",
        "القرآن",
        PrincipleCategory.PRIMARY,
        "Explicit textual evidence from the Quran.",
        requires=("text_reference", "verse_verified"),
        limitations="A reference must be checked against a verified edition; paraphrase is not proof.",
    ),
    Principle(
        "sunnah",
        "Sunnah",
        "السنة",
        PrincipleCategory.PRIMARY,
        "Prophetic practice and reports with an assessed grade.",
        requires=("hadith_reference", "hadith_grade"),
        limitations="Weak or fabricated reports cannot establish an obligation or prohibition.",
    ),
    Principle(
        "ijma",
        "Consensus",
        "الإجماع",
        PrincipleCategory.PRIMARY,
        "Agreement of the qualified scholars of a generation.",
        requires=("consensus_record",),
        limitations="Claiming consensus requires evidence of the actual agreement, not silence.",
    ),
    Principle(
        "qiyas",
        "Analogical reasoning",
        "القياس",
        PrincipleCategory.SECONDARY,
        "Extending a known ruling to a new case through a shared effective cause ('illa).",
        requires=("base_case", "base_ruling", "effective_cause", "cause_present_in_new_case"),
        limitations="The effective cause must be identified and present; similarity of name is not enough.",
    ),
    Principle(
        "istihsan",
        "Juridical preference",
        "الاستحسان",
        PrincipleCategory.SECONDARY,
        "Departing from a strict analogy for a stronger textual or public-interest consideration.",
        requires=("textual_rule", "hardship", "supporting_consideration"),
        limitations="Cannot override an explicit text; it is a constrained preference, not a licence.",
    ),
    Principle(
        "maslahah",
        "Public interest",
        "المصلحة",
        PrincipleCategory.SECONDARY,
        "Considering benefit and harm in light of the objectives of the law.",
        requires=("benefit", "harm", "maqasid_alignment", "no_explicit_contradiction"),
        limitations="Cannot establish a ruling that contradicts explicit evidence.",
    ),
    Principle(
        "sadd_al_dharai",
        "Blocking the means",
        "سد الذرائع",
        PrincipleCategory.SECONDARY,
        "Preventing a permissible means that reliably leads to harm.",
        requires=("means", "harm", "causal_link"),
        limitations="Requires a credible causal link, not speculation about every possible outcome.",
    ),
    Principle(
        "darurah",
        "Necessity",
        "الضرورة",
        PrincipleCategory.SECONDARY,
        "A narrow exception when a genuine necessity threatens a protected interest.",
        requires=("threat", "immediacy", "no_alternative", "minimality"),
        limitations="Necessity is measured, temporary and limited to what removes the threat.",
    ),
    Principle(
        "rukhsah",
        "Concession",
        "الرخصة",
        PrincipleCategory.SECONDARY,
        "A relaxation granted because of hardship.",
        requires=("hardship", "concession_evidence"),
        limitations="Depends on a recognised concession, not on convenience alone.",
    ),
    Principle(
        "urf",
        "Custom",
        "العرف",
        PrincipleCategory.INTERPRETIVE,
        "Established custom informs the meaning of undefined terms.",
        requires=("practice", "widespread", "not_contradicting_text"),
        limitations="Custom cannot make the prohibited permissible or vice versa.",
    ),
    Principle(
        "istishab",
        "Presumption of continuity",
        "الاستصحاب",
        PrincipleCategory.INTERPRETIVE,
        "A prior state remains until evidence establishes a change.",
        requires=("prior_state", "no_evidence_of_change"),
        limitations="A default, not positive evidence; it yields at the first contrary proof.",
    ),
    Principle(
        "maqasid",
        "Objectives of the law",
        "مقاصد الشريعة",
        PrincipleCategory.INTERPRETIVE,
        "Preservation of religion, life, intellect, lineage and property.",
        requires=("objective", "necessity_level"),
        limitations="Objectives guide interpretation; they do not generate rulings by themselves.",
    ),
)


class UsulRegistry:
    def __init__(self, principles: tuple[Principle, ...] = PRINCIPLES) -> None:
        self._principles = {p.id: p for p in principles}

    def all(self) -> list[Principle]:
        return [self._principles[k] for k in sorted(self._principles)]

    def get(self, principle_id: str) -> Principle | None:
        return self._principles.get(principle_id)

    def assess(self, principle_id: str, facts: dict[str, object]) -> PrincipleAssessment:
        principle = self._principles.get(principle_id)
        if principle is None:
            return PrincipleAssessment(principle_id, AssessmentStatus.NOT_APPLICABLE, note="Unknown principle")
        missing = [key for key in principle.requires if key not in facts or facts[key] in (None, "", False)]
        if missing:
            return PrincipleAssessment(
                principle_id,
                AssessmentStatus.INSUFFICIENT,
                missing,
                "Required facts are absent; no conclusion is drawn.",
            )
        if facts.get("contradicts_explicit_text"):
            return PrincipleAssessment(
                principle_id,
                AssessmentStatus.NOT_APPLICABLE,
                note="The principle cannot override explicit evidence.",
            )
        return PrincipleAssessment(principle_id, AssessmentStatus.APPLIED, note=principle.summary)


def principles_for_category(category: PrincipleCategory) -> list[Principle]:
    return [p for p in PRINCIPLES if p.category == category]
