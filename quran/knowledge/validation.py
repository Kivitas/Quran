"""Validation of the knowledge base and taxonomy."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from .graph import KnowledgeGraph
from .taxonomy import Taxonomy


@dataclass
class ValidationIssue:
    severity: str
    code: str
    message: str
    subject: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "severity": self.severity,
            "code": self.code,
            "message": self.message,
            "subject": self.subject,
        }

    def __str__(self) -> str:
        return f"[{self.severity.upper()}] {self.code}: {self.message}"


@dataclass
class ValidationReport:
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not any(issue.severity in {"error", "critical"} for issue in self.issues)

    def add(self, severity: str, code: str, message: str, subject: str = "") -> None:
        self.issues.append(ValidationIssue(severity, code, message, subject))

    def errors(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.severity in {"error", "critical"}]

    def to_dict(self) -> dict[str, object]:
        return {
            "ok": self.ok,
            "issue_count": len(self.issues),
            "issues": [issue.to_dict() for issue in self.issues],
        }

    def to_text(self) -> str:
        if not self.issues:
            return "Knowledge base validation: OK (no issues)"
        lines = [f"Knowledge base validation: {'OK' if self.ok else 'FAILED'} ({len(self.issues)} issues)"]
        lines.extend(f"  {issue}" for issue in self.issues)
        return "\n".join(lines)


def validate_graph(graph: KnowledgeGraph) -> ValidationReport:
    report = ValidationReport()
    if len(graph) == 0:
        report.add("error", "empty_graph", "Knowledge graph contains no entities")
    for entity in graph.nodes():
        if not entity.aliases and entity.type != "domain":
            report.add("warning", "no_aliases", f"Entity {entity.id!r} has no aliases", entity.id)

    for relation, ids in graph.alias_index().ambiguous_aliases().items():
        report.add(
            "warning",
            "ambiguous_alias",
            f"Alias {relation!r} maps to multiple entities: {', '.join(ids)}",
            relation,
        )
    for cycle in graph.cycles():
        report.add("warning", "graph_cycle", "Cycle detected: " + " -> ".join(cycle), cycle[0])
    for entity in graph.nodes():
        if not graph.neighbours(entity.id):
            report.add("info", "isolated_entity", f"Entity {entity.id!r} has no relationships", entity.id)
    return report


def validate_taxonomy(taxonomy: Taxonomy) -> ValidationReport:
    report = ValidationReport()
    if len(taxonomy) == 0:
        report.add("error", "empty_taxonomy", "Taxonomy contains no topics")
    for topic in taxonomy.walk():
        if topic.parent and topic.parent not in taxonomy:
            report.add("error", "dangling_topic", f"Topic {topic.id!r} has unknown parent {topic.parent!r}", topic.id)
        if topic.parent == topic.id:
            report.add("error", "self_parent", f"Topic {topic.id!r} is its own parent", topic.id)
    return report


def validate_rules(rules: Iterable[object], graph: KnowledgeGraph | None = None) -> ValidationReport:
    report = ValidationReport()
    seen: set[str] = set()
    for index, rule in enumerate(rules):
        rule_id = getattr(rule, "id", f"<rule {index}>")
        if rule_id in seen:
            report.add("error", "duplicate_rule", f"Duplicate rule id {rule_id!r}", rule_id)
        seen.add(rule_id)
        if getattr(rule, "ruling", None) is None:
            report.add("error", "missing_ruling", f"Rule {rule_id!r} has no ruling", rule_id)
        evidence = getattr(rule, "evidence", ())
        if not evidence:
            report.add("warning", "missing_evidence", f"Rule {rule_id!r} has no evidence", rule_id)
        elif not any(getattr(item, "verified", False) for item in evidence):
            report.add("warning", "unverified_evidence", f"Rule {rule_id!r} has only unverified evidence", rule_id)
        if not getattr(rule, "domain", ""):
            report.add("info", "no_domain", f"Rule {rule_id!r} declares no domain", rule_id)
        if graph is not None:
            for entity_id in getattr(rule, "ontology_refs", ()):
                if entity_id not in graph:
                    report.add("warning", "unknown_entity_ref", f"Rule {rule_id!r} references unknown entity {entity_id!r}", rule_id)
            for expression in (getattr(rule, "when", None), *getattr(rule, "exceptions", ())):
                if expression is None:
                    continue
                for node in expression.walk():
                    if getattr(node, "name", None) != "entity_matches":
                        continue
                    for argument in getattr(node, "args", ()):
                        if isinstance(argument, str) and argument not in graph:
                            report.add(
                                "warning",
                                "unknown_predicate_entity",
                                f"Rule {rule_id!r} tests unknown entity {argument!r}",
                                rule_id,
                            )
    return report
