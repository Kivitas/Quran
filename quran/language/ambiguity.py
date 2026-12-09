"""Underspecification detection and targeted clarification questions."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..types import MissingInformation


@dataclass(frozen=True)
class AmbiguityRule:
    key: str
    pattern: str
    question: str
    affects: tuple[str, ...]
    exact_object: bool = False


AMBIGUITY_RULES: tuple[AmbiguityRule, ...] = (
    AmbiguityRule(
        key="bank_role",
        pattern=r"\b(?:work(?:ing)?|job|employed|employment|career|internship)\b.{0,25}\bbank\b|\bbank\b.{0,25}\b(?:work|job|employment|career)\b",
        question="Which role and duties would the bank job involve (e.g. software, cleaning, security, interest-bearing lending, advisory)?",
        affects=("finance.riba", "employment.income_source"),
    ),
    AmbiguityRule(
        key="slaughter_method",
        pattern=r"\b(?:meat|chicken|beef|lamb|goat|restaurant|butcher|gelatin)\b",
        question="Is the meat or animal-derived ingredient certified halal, and how was the animal slaughtered?",
        affects=("food.slaughter", "food.certification"),
    ),
    AmbiguityRule(
        key="undisclosed_ingredients",
        pattern=r"\b(?:undisclosed|unknown|not disclosed|unspecified|secret|mystery)\b.{0,25}\b(?:ingredient|contents?|recipe|additive)s?\b|\b(?:ingredient|contents?|recipe|additive)s?\b.{0,20}\b(?:undisclosed|unknown|not disclosed|unspecified)\b",
        question="What are the actual ingredients or additives, and do they include animal-derived or intoxicating substances?",
        affects=("food.ingredients", "food.additives"),
    ),
    AmbiguityRule(
        key="alcohol_use",
        pattern=r"\b(?:alcohol|ethanol|wine|beer|spirits?)\b",
        question="Is the alcohol intended for drinking, or is it a solvent/cleaning/medical ingredient with no intoxicating use?",
        affects=("food.intoxicants", "hygiene.alcohol_products"),
    ),
    AmbiguityRule(
        key="gambling_involvement",
        pattern=r"\b(?:gambl(?:e|ing|er)|betting|casino|lottery|wager)\b",
        question="Is the involvement playing for stakes, operating/facilitating the gambling, or merely describing/studying it?",
        affects=("finance.gambling", "technology.facilitation"),
    ),
    AmbiguityRule(
        key="software_purpose",
        pattern=r"\b(?:app|application|software|website|platform|code|script|system|bot)\b",
        question="What does the software actually do, who uses it, and how is it monetised?",
        affects=("technology.software", "technology.facilitation", "business.income"),
    ),
    AmbiguityRule(
        key="security_authorisation",
        pattern=r"\b(?:hack|hacking|pentest|penetration test|vulnerability|exploit|malware|scanner)\b",
        question="Is the security work authorised in writing by the system owner and limited to the agreed scope?",
        affects=("cybersecurity.authorisation", "cybersecurity.harm"),
    ),
    AmbiguityRule(
        key="content_context",
        pattern=r"\b(?:movie|film|series|anime|game|music|song|book|novel)\b",
        question="Are you creating/performing the content, or watching/consuming it? Does the content itself promote the prohibited act?",
        affects=("entertainment.content", "entertainment.consumption"),
    ),
    AmbiguityRule(
        key="income_mix",
        pattern=r"\b(?:one of (?:its|the|their) (?:many )?products|some (?:of (?:its|the|their) )?products|part of the (?:income|revenue)|mixed income|mostly halal|portfolio of products)\b",
        question="What share of the income comes from the disputed product or activity, and what is your actual role in it?",
        affects=("business.income", "business.partnership"),
    ),
    AmbiguityRule(
        key="medical_necessity",
        pattern=r"\b(?:medicine|medication|drug|treatment|vaccine|surgery|prescription)\b",
        question="Is this a prescribed or medically necessary treatment, and is a permissible alternative available?",
        affects=("medicine.necessity", "medicine.animal_ingredients"),
    ),
)


@dataclass
class AmbiguityReport:
    flags: list[str] = field(default_factory=list)
    missing: list[MissingInformation] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {"flags": list(self.flags), "missing": [m.to_dict() for m in self.missing]}


def detect_ambiguities(text: str, *, rules: tuple[AmbiguityRule, ...] = AMBIGUITY_RULES) -> AmbiguityReport:
    lower = text.lower()
    report = AmbiguityReport()
    for rule in rules:
        if re.search(rule.pattern, lower):
            report.flags.append(rule.key)
            report.missing.append(MissingInformation(rule.key, rule.question, list(rule.affects)))
    return report


def detect_multi_question(text: str) -> bool:
    return text.count("?") > 1 or bool(re.search(r"\b(?:and|also|plus)\b.{0,40}\?", text, re.I))
