"""Rules, their schema, and the rule-set registry."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from ..constants import MADHHABS, SOURCE_TIERS
from ..data import data_path
from ..exceptions import RuleConflictError, RuleNotFoundError, RuleValidationError
from ..knowledge.validation import ValidationReport, validate_rules
from ..logic.contradictions import find_contradictions
from ..logic.dependencies import DependencyGraph
from ..logic.expressions import Expr, Not, Predicate, parse
from ..types import ConfidenceLevel, Evidence, Ruling
from .evidence import EvidenceResolver

RULE_ID_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]{2,63}$")
VALID_SCOPES = {"general", "specific", "exception", "override"}

#: Explanations of the classification distinctions used across the engine.
RULING_NOTES: dict[Ruling, str] = {
    Ruling.HALAL: "Explicitly permitted; the act itself is not blameworthy.",
    Ruling.HARAM: "Explicitly prohibited; committing it is sinful.",
    Ruling.WAJIB: "Binding obligation established by evidence; omission is sinful.",
    Ruling.FARD: "An obligation that is individually binding (fard 'ayn) rather than collective.",
    Ruling.MANDUB: "Recommended: rewarded when done, not blamed when omitted.",
    Ruling.MUSTAHABB: "Recommended; used interchangeably with mandub in most usuli works.",
    Ruling.MAKRUH: "Disliked: blameworthy but less severe than haram; some schools split tanzihi and tahrimi.",
    Ruling.MUBAH: "Permitted and neutral: no reward or blame attached to the act itself.",
    Ruling.MASHBOOH: "Doubtful: the object or the evidence is not established; caution is advised.",
    Ruling.DISPUTED: "Recognised disagreement between schools; the engine preserves both positions.",
    Ruling.UNKNOWN: "The engine has no applicable rule for this scenario.",
    Ruling.INSUFFICIENT_INFORMATION: "Facts required for a defensible classification are missing.",
    Ruling.NOT_APPLICABLE: "No actionable act is described (for example, discussing or avoiding it).",
}


@dataclass(frozen=True)
class Rule:
    """A typed, evidence-bearing inference rule.

    ``priority`` affects execution order and explicit override handling only.
    It never claims religious superiority; precedence is computed from
    applicability, specificity, evidence tier and scope.
    """

    id: str
    ruling: Ruling
    when: Expr
    domain: str
    topic: str = ""
    description: str = ""
    priority: int = 100
    madhhabs: tuple[str, ...] = ("general",)
    evidence: tuple[Evidence, ...] = ()
    interpretation: str = ""
    confidence_level: ConfidenceLevel = ConfidenceLevel.MODERATE
    depends_on: tuple[str, ...] = ()
    exceptions: tuple[Expr, ...] = ()
    ontology_refs: tuple[str, ...] = ()
    version: str = "1.0"
    scope: str = "general"
    user_defined: bool = False
    source_notes: str = ""

    def __post_init__(self) -> None:
        if not RULE_ID_PATTERN.match(self.id):
            raise RuleValidationError(f"Invalid rule id {self.id!r}: expected UPPER_SNAKE_CASE")
        object.__setattr__(self, "ruling", Ruling.canonical(self.ruling))
        if not isinstance(self.when, Expr):
            raise RuleValidationError(f"Rule {self.id} requires a logical expression in 'when'")
        if self.priority < 0:
            raise RuleValidationError(f"Rule {self.id} has a negative priority")
        if self.scope not in VALID_SCOPES:
            raise RuleValidationError(f"Rule {self.id} has invalid scope {self.scope!r}")
        schools = tuple(dict.fromkeys(s.strip().lower() for s in self.madhhabs) or ("general",))
        for school in schools:
            if school not in MADHHABS and school != "general":
                raise RuleValidationError(f"Rule {self.id} references unknown madhhab {school!r}")
        object.__setattr__(self, "madhhabs", schools)
        if not self.evidence:
            # Allowed, but callers should surface the warning.
            pass

    # -- derived properties ----------------------------------------------
    @property
    def verified(self) -> bool:
        return bool(self.evidence) and all(item.verified for item in self.evidence)

    @property
    def source_tier(self) -> float:
        if not self.evidence:
            return 0.0
        return max(SOURCE_TIERS.get(item.type.value, 0.0) for item in self.evidence)

    @property
    def evidence_verification(self) -> float:
        if not self.evidence:
            return 0.0
        return sum(1 for item in self.evidence if item.verified) / len(self.evidence)

    @property
    def specificity(self) -> int:
        """Specificity that does not let negated guards inflate the score.

        A rule with ``entity_matches("insurance")`` is more specific to insurance than a
        rule guarded by a dozen ``NOT ...`` clauses.  Guards are filters, not identifiers,
        so they no longer count toward specificity.
        """
        non_negated = 0
        string_args = 0
        has_entity_match = False

        def walk(expr: Any, negated: bool = False) -> None:
            nonlocal non_negated, string_args, has_entity_match
            if isinstance(expr, Not):
                walk(expr.operand, not negated)
                return
            if isinstance(expr, Predicate):
                if not negated:
                    non_negated += 1
                    string_args += sum(1 for arg in expr.args if isinstance(arg, str))
                    if expr.name in {"entity_matches", "mentioned"}:
                        has_entity_match = True
                return
            # Composite nodes: recurse over their children, preserving negation.
            if hasattr(expr, "operands"):
                for child in expr.operands:
                    walk(child, negated)
            elif hasattr(expr, "operand") and not isinstance(expr, Not):
                walk(expr.operand, negated)
            elif hasattr(expr, "antecedent"):
                walk(expr.antecedent, negated)
                walk(expr.consequent, negated)
            elif hasattr(expr, "left"):
                walk(expr.left, negated)
                walk(expr.right, negated)
            elif hasattr(expr, "value") and hasattr(expr, "exception"):
                walk(expr.value, negated)
                walk(expr.exception, negated)
            elif hasattr(expr, "value") and hasattr(expr, "condition"):
                walk(expr.value, negated)
                walk(expr.condition, negated)
            elif hasattr(expr, "claim"):
                walk(expr.claim, negated)
                walk(expr.reason, negated)
            elif hasattr(expr, "body"):
                walk(expr.body, negated)

        walk(self.when)
        specificity = non_negated + string_args
        if has_entity_match:
            specificity += 4
        if self.scope == "specific":
            specificity += 3
        elif self.scope == "override":
            specificity += 5
        return specificity

    @property
    def strictness(self) -> int:
        for node in self.when.walk():
            if getattr(node, "name", "") == "strict_mode":
                return 1
        return 0

    def applies_to(self, madhhab: str) -> bool:
        return "general" in self.madhhabs or madhhab in self.madhhabs

    def prefers_school(self, madhhab: str) -> bool:
        return madhhab in self.madhhabs

    @property
    def precedence_key(self) -> tuple[float, ...]:
        """Higher sorts earlier; used only inside the resolver."""
        return (
            1.0 if self.scope == "override" else 0.0,
            float(self.specificity),
            self.evidence_verification,
            self.source_tier,
            float(self.priority),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "ruling": self.ruling.value,
            "domain": self.domain,
            "topic": self.topic,
            "description": self.description,
            "priority": self.priority,
            "madhhabs": list(self.madhhabs),
            "evidence": [e.to_dict() for e in self.evidence],
            "interpretation": self.interpretation,
            "confidence_level": self.confidence_level.value,
            "depends_on": list(self.depends_on),
            "exceptions": [e.describe() for e in self.exceptions],
            "when": self.when.describe(),
            "specificity": self.specificity,
            "verified": self.verified,
            "scope": self.scope,
            "version": self.version,
            "user_defined": self.user_defined,
            "source_notes": self.source_notes,
        }


def parse_rule(
    data: dict[str, Any],
    resolver: EvidenceResolver,
    *,
    source: str = "<inline>",
    user_defined: bool = False,
) -> Rule:
    """Build a :class:`Rule` from a mapping (YAML or API input)."""
    try:
        rule_id = str(data["id"])
        ruling = Ruling.canonical(data["ruling"])
        when = data["when"]
        domain = str(data.get("domain", "general"))
    except KeyError as exc:
        raise RuleValidationError(f"Rule in {source} missing required field {exc.args[0]!r}") from exc

    if not isinstance(when, str):
        raise RuleValidationError(f"Rule {rule_id} field 'when' must be a DSL string")
    expression = parse(when)
    raw_exceptions = data.get("exceptions", []) or []
    exceptions = tuple(parse(item) for item in raw_exceptions)
    evidence_items = data.get("evidence", []) or []
    evidence = resolver.resolve_many(evidence_items)

    madhhabs = data.get("madhhabs", data.get("madhhab", ["general"]))
    if isinstance(madhhabs, str):
        madhhabs = [madhhabs]
    depends_on = data.get("depends_on", []) or []
    if isinstance(depends_on, str):
        depends_on = [depends_on]

    return Rule(
        id=rule_id,
        ruling=ruling,
        when=expression,
        domain=domain,
        topic=str(data.get("topic", "")),
        description=str(data.get("description", "")),
        priority=int(data.get("priority", 100)),
        madhhabs=tuple(madhhabs),
        evidence=evidence,
        interpretation=str(data.get("interpretation", "")),
        confidence_level=ConfidenceLevel(str(data.get("confidence_level", "MODERATE")).upper()),
        depends_on=tuple(str(d) for d in depends_on),
        exceptions=exceptions,
        ontology_refs=tuple(data.get("ontology_refs", []) or []),
        version=str(data.get("version", "1.0")),
        scope=str(data.get("scope", "general")),
        user_defined=user_defined,
        source_notes=str(data.get("source_notes", "")),
    )


class RuleSet:
    """Registry of rules loaded from bundled YAML or user registrations."""

    def __init__(self, rules: Iterable[Rule] | None = None) -> None:
        self._rules: dict[str, Rule] = {}
        self._resolver = EvidenceResolver()
        self._loaded_files: list[str] = []
        for rule in rules or ():
            self.register(rule)

    # -- access -----------------------------------------------------------
    def __len__(self) -> int:
        return len(self._rules)

    def __contains__(self, rule_id: object) -> bool:
        return rule_id in self._rules

    def __iter__(self):
        return iter(self._rules.values())

    def get(self, rule_id: str) -> Rule:
        try:
            return self._rules[rule_id]
        except KeyError:
            raise RuleNotFoundError(f"Unknown rule id {rule_id!r}") from None

    def all(self) -> list[Rule]:
        return [self._rules[k] for k in sorted(self._rules)]

    def clone(self) -> RuleSet:
        clone = RuleSet()
        for rule in self.all():
            clone.register(rule)
        return clone

    def domains(self) -> list[str]:
        return sorted({rule.domain for rule in self._rules.values()})

    def find(
        self,
        *,
        domain: str | None = None,
        topic: str | None = None,
        madhhab: str | None = None,
        include_user: bool = True,
        ruling: Ruling | None = None,
    ) -> list[Rule]:
        results = []
        for rule in self._rules.values():
            if not include_user and rule.user_defined:
                continue
            if domain and rule.domain != domain:
                continue
            if topic and topic.lower() not in rule.topic.lower():
                continue
            if madhhab and not rule.applies_to(madhhab):
                continue
            if ruling and rule.ruling is not ruling:
                continue
            results.append(rule)
        return sorted(results, key=lambda r: r.id)

    def for_domains(self, domains: Iterable[str], madhhab: str) -> list[Rule]:
        wanted = set(domains)
        return sorted(
            (rule for rule in self._rules.values() if rule.domain in wanted and rule.applies_to(madhhab)),
            key=lambda r: r.id,
        )

    # -- mutation ---------------------------------------------------------
    def register(self, rule: Rule, *, replace: bool = False) -> Rule:
        existing = self._rules.get(rule.id)
        if existing is not None:
            if not replace:
                raise RuleConflictError(f"Rule {rule.id!r} already exists; refusing to overwrite")
            if existing.verified and rule.user_defined:
                raise RuleConflictError(
                    f"Rule {rule.id!r} is bundled verified material; user rules cannot replace it"
                )
        self._rules[rule.id] = rule
        return rule

    def add(self, data: dict[str, Any], *, user_defined: bool = False, replace: bool = False) -> Rule:
        rule = parse_rule(data, self._resolver, source="<api>", user_defined=user_defined)
        return self.register(rule, replace=replace)

    def remove(self, rule_id: str, *, user_defined_only: bool = True) -> None:
        rule = self.get(rule_id)
        if user_defined_only and not rule.user_defined:
            raise RuleConflictError(f"Refusing to remove bundled rule {rule_id!r}")
        del self._rules[rule_id]

    def load_yaml_document(self, document: Any, *, source: str = "<yaml>") -> list[Rule]:
        if not isinstance(document, dict) or "rules" not in document:
            raise RuleValidationError(f"Rule file {source} must contain a 'rules' list")
        loaded = []
        for entry in document["rules"] or []:
            rule = parse_rule(entry, self._resolver, source=source)
            self.register(rule, replace=False)
            loaded.append(rule)
        return loaded

    def load_file(self, path: Path) -> list[Rule]:
        import yaml

        with path.open("r", encoding="utf-8") as handle:
            document = yaml.safe_load(handle) or {}
        loaded = self.load_yaml_document(document, source=str(path))
        self._loaded_files.append(str(path))
        return loaded

    def load_builtin(self) -> list[Rule]:
        rules_dir = data_path("rules")
        if not rules_dir.is_dir():
            return []
        loaded: list[Rule] = []
        for path in sorted(rules_dir.glob("*.yaml")):
            loaded.extend(self.load_file(path))
        return loaded

    # -- analysis ---------------------------------------------------------
    def dependency_graph(self) -> DependencyGraph:
        graph = DependencyGraph()
        for rule in self._rules.values():
            graph.add(rule.id, rule.depends_on)
        return graph

    def validate(self, graph: Any | None = None) -> ValidationReport:
        report = validate_rules(self.all(), graph=graph)
        try:
            cycles = self.dependency_graph().detect_cycles()
        except Exception as exc:  # pragma: no cover - defensive
            report.add("error", "dependency_graph", str(exc))
            cycles = []
        for cycle in cycles:
            report.add("error", "rule_cycle", "Circular dependency: " + " -> ".join(cycle), cycle[0])
        for contradiction in find_contradictions(cast(Any, self.all())):
            report.add(
                "warning",
                "rule_contradiction",
                contradiction.detail,
                contradiction.left_rule,
            )
        for rule in self._rules.values():
            if rule.user_defined:
                report.add("info", "user_rule", f"User-defined rule {rule.id!r} is active", rule.id)
            if not rule.verified and rule.evidence:
                report.add("info", "partially_verified", f"Rule {rule.id!r} has unverified evidence", rule.id)
        return report

    def stats(self) -> dict[str, Any]:
        verified = sum(1 for r in self._rules.values() if r.verified)
        total_evidence = sum(len(r.evidence) for r in self._rules.values())
        verified_evidence = sum(1 for r in self._rules.values() for e in r.evidence if e.verified)
        return {
            "rules": len(self._rules),
            "verified_rules": verified,
            "user_rules": sum(1 for r in self._rules.values() if r.user_defined),
            "domains": len(self.domains()),
            "evidence_items": total_evidence,
            "verified_evidence": verified_evidence,
            "files_loaded": list(self._loaded_files),
        }
