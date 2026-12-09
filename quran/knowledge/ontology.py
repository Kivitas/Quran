"""Ontology loading and the high-level knowledge-base facade."""

from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING, Any

from ..data import load_yaml
from ..language.entities import EntityRecognizer
from ..types import EntityMention
from .entities import Entity
from .graph import KnowledgeGraph
from .relationships import RELATION_WEIGHTS, Edge, RelationType
from .search import SearchEngine, SearchHit
from .taxonomy import Taxonomy, Topic
from .validation import ValidationReport, validate_graph, validate_taxonomy

if TYPE_CHECKING:  # pragma: no cover
    from ..jurisprudence.rulings import Rule, RuleSet


class KnowledgeBase:
    """Public knowledge-base API exposed as ``checker.knowledge``."""

    def __init__(self, graph: KnowledgeGraph, taxonomy: Taxonomy | None = None) -> None:
        self.graph = graph
        self.taxonomy = taxonomy or Taxonomy()
        self.search_engine = SearchEngine(graph)
        self._recognizer = EntityRecognizer(graph.aliases())
        self._rules: RuleSet | None = None

    # -- construction -----------------------------------------------------
    @classmethod
    def from_document(cls, document: dict[str, Any], taxonomy: Taxonomy | None = None) -> KnowledgeBase:
        graph = KnowledgeGraph()
        for entry in document.get("entities", []) or []:
            graph.add_entity(Entity.from_dict(entry))
        for entry in document.get("relations", []) or []:
            relation = RelationType.parse(entry["relation"])
            weight = float(entry.get("weight", RELATION_WEIGHTS.get(relation, 1.0)))
            graph.add_edge(
                Edge(
                    source=str(entry["source"]).lower(),
                    relation=relation,
                    target=str(entry["target"]).lower(),
                    weight=weight,
                    note=str(entry.get("note", "")),
                )
            )
        if taxonomy is None:
            taxonomy = Taxonomy()
            for node_id, data in (document.get("taxonomy") or {}).items():
                taxonomy.add(
                    Topic(
                        id=str(node_id),
                        label=str((data or {}).get("label", node_id)),
                        parent=(data or {}).get("parent"),
                        aliases=tuple((data or {}).get("aliases", ())),
                    )
                )
        return cls(graph, taxonomy)

    @classmethod
    def bundled(cls) -> KnowledgeBase:
        from ..domains import registry as domain_registry

        document = load_yaml("ontology.yaml")
        return cls.from_document(document, taxonomy=domain_registry().taxonomy())

    # -- wiring -----------------------------------------------------------
    def bind_rules(self, rules: RuleSet) -> None:
        self._rules = rules

    def recognizer(self) -> EntityRecognizer:
        return self._recognizer

    # -- public API -------------------------------------------------------
    def find(self, term: str) -> list[Entity]:
        """Find entities matching an id, label or alias."""
        return self.graph.find(term)

    def search(self, query: str, limit: int = 10) -> list[SearchHit]:
        return self.search_engine.search(query, limit=limit)

    def related(self, term: str, depth: int = 3):
        return self.graph.related(term, depth=depth)

    def explain_relationship(self, source: str, target: str) -> str:
        return self.graph.explain_relationship(source, target)

    def entities_in(self, text: str) -> list[EntityMention]:
        return self._recognizer.recognize(text)

    def get_topic(self, topic: str) -> dict[str, Any]:
        return self.taxonomy.get_topic(topic)

    def get_subtopics(self, topic: str) -> list[str]:
        return self.taxonomy.get_subtopics(topic)

    def topics(self) -> list[Topic]:
        return self.taxonomy.walk()

    def find_rules(
        self,
        domain: str | None = None,
        topic: str | None = None,
        madhhab: str | None = None,
    ) -> list[Rule]:
        if self._rules is None:
            return []
        return self._rules.find(domain=domain, topic=topic, madhhab=madhhab)

    def validate(self) -> ValidationReport:
        report = validate_graph(self.graph)
        tax_report = validate_taxonomy(self.taxonomy)
        report.issues.extend(tax_report.issues)
        if self._rules is not None:
            rule_report = self._rules.validate(self.graph)
            report.issues.extend(rule_report.issues)
        return report

    def stats(self) -> dict[str, Any]:
        stats = self.graph.stats()
        stats["topics"] = len(self.taxonomy)
        if self._rules is not None:
            stats["rules"] = len(self._rules)
        return stats

    def subgraph(self, term: str, radius: int = 2) -> tuple[list[Entity], list[Edge]]:
        entity = self.graph.one(term)
        if entity is None:
            raise KeyError(f"Unknown term {term!r}")
        return self.graph.subgraph(entity.id, radius)

    def random_topics(self, limit: int = 10) -> list[str]:
        return [topic.id for topic in self.taxonomy.roots()][:limit]


@lru_cache(maxsize=1)
def bundled_knowledge() -> KnowledgeBase:
    return KnowledgeBase.bundled()
