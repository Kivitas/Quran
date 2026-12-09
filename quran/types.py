"""Core data model: rulings, scenarios, evidence, metrics and results."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any

from .truth import TruthValue

if TYPE_CHECKING:  # pragma: no cover
    from .explanations.trace import TraceEntry


class Ruling(str, Enum):
    """Islamic classification values understood by the engine."""

    HALAL = "HALAL"
    HARAM = "HARAM"
    WAJIB = "WAJIB"
    FARD = "FARD"
    MANDUB = "MANDUB"
    MUSTAHABB = "MUSTAHABB"
    MAKRUH = "MAKRUH"
    MUBAH = "MUBAH"
    MASHBOOH = "MASHBOOH"
    DISPUTED = "DISPUTED"
    UNKNOWN = "UNKNOWN"
    INSUFFICIENT_INFORMATION = "INSUFFICIENT_INFORMATION"
    NOT_APPLICABLE = "NOT_APPLICABLE"

    @classmethod
    def canonical(cls, value: str | Ruling) -> Ruling:
        if isinstance(value, Ruling):
            return value
        raw = str(value).strip().upper().replace("-", "_").replace(" ", "_")
        aliases = {
            "HALAAL": "HALAL",
            "HARAAM": "HARAM",
            "MUSTAHAB": "MUSTAHABB",
            "SUNNAH": "MANDUB",
            "MANDOOB": "MANDUB",
            "MAKROOH": "MAKRUH",
            "DOUBTFUL": "MASHBOOH",
            "MASHBUH": "MASHBOOH",
            "MASHBOOH": "MASHBOOH",
            "INSUFFICIENT": "INSUFFICIENT_INFORMATION",
            "NEEDS_INFORMATION": "INSUFFICIENT_INFORMATION",
            "NA": "NOT_APPLICABLE",
        }
        normalised = aliases.get(raw, raw)
        return cls(normalised)

    @property
    def is_permissive(self) -> bool:
        return self in {
            Ruling.HALAL,
            Ruling.MUBAH,
            Ruling.MANDUB,
            Ruling.MUSTAHABB,
            Ruling.WAJIB,
            Ruling.FARD,
        }

    @property
    def is_restrictive(self) -> bool:
        return self in {Ruling.HARAM, Ruling.MAKRUH}

    @property
    def is_indeterminate(self) -> bool:
        return not (self.is_permissive or self.is_restrictive)


class EvidenceType(str, Enum):
    QURAN = "QURAN"
    HADITH = "HADITH"
    IJMA = "IJMA"
    QIYAS = "QIYAS"
    ISTIHSAN = "ISTIHSAN"
    MASLAHAH = "MASLAHAH"
    URf = "URF"
    INSTITUTIONAL = "INSTITUTIONAL"
    SCIENTIFIC = "SCIENTIFIC"
    CLASSICAL = "CLASSICAL"
    SCHOLARLY = "SCHOLARLY"
    TECHNICAL = "TECHNICAL"

    @classmethod
    def parse(cls, value: str | EvidenceType) -> EvidenceType:
        if isinstance(value, EvidenceType):
            return value
        raw = str(value).strip().upper()
        if raw == "URF":
            return cls.URf
        return cls(raw)


@dataclass(frozen=True)
class Evidence:
    """A traceable source supporting (or limiting) a rule.

    ``verified`` records whether the maintainers checked the reference against a
    primary source.  Unverified evidence is surfaced in results, never hidden.
    """

    type: EvidenceType
    reference: str
    verified: bool = False
    note: str = ""
    uri: str | None = None
    school: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "type", EvidenceType.parse(self.type))
        if not self.reference.strip():
            raise ValueError("Evidence reference must not be empty")

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type.value,
            "reference": self.reference,
            "verified": self.verified,
            "note": self.note,
            "uri": self.uri,
            "school": self.school,
        }


class ConfidenceLevel(str, Enum):
    HIGH = "HIGH"
    MODERATE = "MODERATE"
    LIMITED = "LIMITED"
    INSUFFICIENT = "INSUFFICIENT"


@dataclass
class Condition:
    """A condition discovered in the user's question."""

    kind: str
    text: str
    antecedent: str = ""
    consequent: str = ""
    satisfied: bool | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "text": self.text,
            "antecedent": self.antecedent,
            "consequent": self.consequent,
            "satisfied": self.satisfied,
        }


@dataclass
class MissingInformation:
    key: str
    question: str
    affects: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"key": self.key, "question": self.question, "affects": list(self.affects)}


@dataclass
class EntityMention:
    surface: str
    canonical: str
    node_type: str = "concept"
    start: int = 0
    end: int = 0
    method: str = "alias"

    def to_dict(self) -> dict[str, Any]:
        return {
            "surface": self.surface,
            "canonical": self.canonical,
            "node_type": self.node_type,
            "start": self.start,
            "end": self.end,
            "method": self.method,
        }


@dataclass
class QuotedClaim:
    text: str
    attribution: str
    speaker: str = "third_party"

    def to_dict(self) -> dict[str, Any]:
        return {"text": self.text, "attribution": self.attribution, "speaker": self.speaker}


@dataclass
class Scenario:
    """Structured representation of the situation described by the user.

    Every field is optional because PORK must preserve missing information
    rather than invent it.
    """

    text: str = ""
    normalized: str = ""
    language: str = "en"
    sentences: list[str] = field(default_factory=list)
    clauses: list[str] = field(default_factory=list)
    tokens: list[str] = field(default_factory=list)
    lemmas: list[str] = field(default_factory=list)

    actor: str | None = None
    actor_kind: str = "unspecified"
    action: str | None = None
    actions: list[str] = field(default_factory=list)
    object: str | None = None
    objects: list[str] = field(default_factory=list)
    recipient: str | None = None
    intention: str | None = None
    purpose: str | None = None
    method: str | None = None
    context: str | None = None
    domain: str | None = None
    topic: str | None = None
    topics: list[str] = field(default_factory=list)

    #: How the user relates to the activity (performing, discussing, selling...).
    mode: str = "asking"
    negated: bool = False
    negation_scope: list[str] = field(default_factory=list)
    hypothetical: bool = False
    conditional: bool = False
    temporal: str = "unspecified"
    repetition: bool = False
    completed: bool = False
    ongoing: bool = False

    conditions: list[Condition] = field(default_factory=list)
    modifiers: list[str] = field(default_factory=list)
    entities: list[EntityMention] = field(default_factory=list)
    relationships: list[tuple[str, str, str]] = field(default_factory=list)
    quoted_claims: list[QuotedClaim] = field(default_factory=list)
    ambiguity: list[str] = field(default_factory=list)
    missing_information: list[MissingInformation] = field(default_factory=list)

    attributes: dict[str, Any] = field(default_factory=dict)
    facts: dict[str, TruthValue] = field(default_factory=dict)
    domain_scores: dict[str, float] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def entity_ids(self) -> list[str]:
        return [e.canonical for e in self.entities]

    def has_entity(self, node_id: str) -> bool:
        return node_id in self.entity_ids()

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "language": self.language,
            "actor": self.actor,
            "actor_kind": self.actor_kind,
            "action": self.action,
            "actions": list(self.actions),
            "object": self.object,
            "objects": list(self.objects),
            "recipient": self.recipient,
            "intention": self.intention,
            "purpose": self.purpose,
            "method": self.method,
            "context": self.context,
            "domain": self.domain,
            "topic": self.topic,
            "topics": list(self.topics),
            "mode": self.mode,
            "negated": self.negated,
            "negation_scope": list(self.negation_scope),
            "hypothetical": self.hypothetical,
            "conditional": self.conditional,
            "temporal": self.temporal,
            "repetition": self.repetition,
            "completed": self.completed,
            "ongoing": self.ongoing,
            "conditions": [c.to_dict() for c in self.conditions],
            "modifiers": list(self.modifiers),
            "entities": [e.to_dict() for e in self.entities],
            "relationships": [list(r) for r in self.relationships],
            "quoted_claims": [q.to_dict() for q in self.quoted_claims],
            "ambiguity": list(self.ambiguity),
            "missing_information": [m.to_dict() for m in self.missing_information],
            "attributes": dict(self.attributes),
            "facts": {k: v.value for k, v in self.facts.items()},
            "domain_scores": dict(self.domain_scores),
            "notes": list(self.notes),
        }


@dataclass
class Metrics:
    """Evidence-completeness metrics.

    These are not probabilities of religious correctness.  They describe how
    complete the engine's own inputs were.
    """

    context_completeness: float = 0.0
    source_coverage: float = 0.0
    rule_coverage: float = 0.0
    evidence_verification: float = 0.0
    scholarly_agreement: float = 0.0
    parser_reliability: float = 0.0
    inference_consistency: float = 0.0
    conflict_count: int = 0
    notes: list[str] = field(default_factory=list)

    @property
    def overall(self) -> float:
        parts = [
            self.context_completeness,
            self.source_coverage,
            self.rule_coverage,
            self.evidence_verification,
            self.parser_reliability,
            self.inference_consistency,
        ]
        return round(sum(parts) / len(parts), 4)

    @property
    def level(self) -> ConfidenceLevel:
        score = self.overall
        if score >= 0.8 and self.conflict_count == 0:
            return ConfidenceLevel.HIGH
        if score >= 0.6:
            return ConfidenceLevel.MODERATE
        if score >= 0.35:
            return ConfidenceLevel.LIMITED
        return ConfidenceLevel.INSUFFICIENT

    def to_dict(self) -> dict[str, Any]:
        return {
            "context_completeness": round(self.context_completeness, 4),
            "source_coverage": round(self.source_coverage, 4),
            "rule_coverage": round(self.rule_coverage, 4),
            "evidence_verification": round(self.evidence_verification, 4),
            "scholarly_agreement": round(self.scholarly_agreement, 4),
            "parser_reliability": round(self.parser_reliability, 4),
            "inference_consistency": round(self.inference_consistency, 4),
            "conflict_count": self.conflict_count,
            "overall": self.overall,
            "level": self.level.value,
            "notes": list(self.notes),
        }


@dataclass
class RuleApplication:
    rule_id: str
    ruling: Ruling
    priority: int
    specificity: int
    madhhab: str
    description: str = ""
    evidence_verified: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "ruling": self.ruling.value,
            "priority": self.priority,
            "specificity": self.specificity,
            "madhhab": self.madhhab,
            "description": self.description,
            "evidence_verified": self.evidence_verified,
        }


@dataclass
class Result:
    """The complete, explainable outcome of one analysis."""

    query: str
    ruling: Ruling
    explanation: str = ""
    context: dict[str, Any] = field(default_factory=dict)
    conditions: list[Condition] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)
    alternatives: list[dict[str, Any]] = field(default_factory=list)
    reasoning_trace: list[TraceEntry] = field(default_factory=list)
    metrics: Metrics = field(default_factory=Metrics)
    matched_rules: list[RuleApplication] = field(default_factory=list)
    conflicts: list[dict[str, Any]] = field(default_factory=list)
    missing_information: list[MissingInformation] = field(default_factory=list)
    domain: str | None = None
    topic: str | None = None
    madhhab: str = "general"
    scenario: Scenario | None = None
    disclaimers: list[str] = field(default_factory=list)
    related_concepts: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    # -- convenience ------------------------------------------------------
    @property
    def confidence_level(self) -> ConfidenceLevel:
        return self.metrics.level

    @property
    def is_definitive(self) -> bool:
        return self.ruling not in {
            Ruling.UNKNOWN,
            Ruling.INSUFFICIENT_INFORMATION,
            Ruling.DISPUTED,
            Ruling.MASHBOOH,
        }

    def explain(self, verbose: bool = False) -> str:
        from .explanations.formatter import format_explanation

        return format_explanation(self, verbose=verbose)

    def explain_rules(self) -> str:
        from .explanations.formatter import format_rules

        return format_rules(self)

    def explain_conflicts(self) -> str:
        from .explanations.formatter import format_conflicts

        return format_conflicts(self)

    def explain_evidence(self) -> str:
        from .explanations.formatter import format_evidence

        return format_evidence(self)

    def to_text(self) -> str:
        from .explanations.formatter import format_text

        return format_text(self)

    def to_markdown(self) -> str:
        from .explanations.formatter import format_markdown

        return format_markdown(self)

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False, sort_keys=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "query": self.query,
            "ruling": self.ruling.value,
            "explanation": self.explanation,
            "domain": self.domain,
            "topic": self.topic,
            "madhhab": self.madhhab,
            "confidence": self.metrics.to_dict(),
            "context": self.context,
            "conditions": [c.to_dict() for c in self.conditions],
            "evidence": [e.to_dict() for e in self.evidence],
            "alternatives": self.alternatives,
            "matched_rules": [r.to_dict() for r in self.matched_rules],
            "conflicts": self.conflicts,
            "missing_information": [m.to_dict() for m in self.missing_information],
            "reasoning_trace": [t.to_dict() for t in self.reasoning_trace],
            "related_concepts": list(self.related_concepts),
            "disclaimers": list(self.disclaimers),
            "notes": list(self.notes),
            "scenario": self.scenario.to_dict() if self.scenario else None,
        }


@dataclass
class ComparisonResult:
    """Per-madhhab outcomes for one query, preserving disagreements."""

    query: str
    results: dict[str, Result] = field(default_factory=dict)
    consensus: Ruling = Ruling.DISPUTED
    agreement: bool = False
    summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "query": self.query,
            "consensus": self.consensus.value,
            "agreement": self.agreement,
            "summary": self.summary,
            "results": {school: result.to_dict() for school, result in self.results.items()},
        }

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def to_text(self) -> str:
        from .explanations.formatter import format_comparison

        return format_comparison(self)

    def __iter__(self):
        return iter(self.results.items())

    def __len__(self) -> int:
        return len(self.results)
