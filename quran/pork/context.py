"""Analysis context shared by predicates, rules and the resolver."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..config import Config
from ..knowledge.graph import KnowledgeGraph
from ..truth import TruthValue
from ..types import EntityMention, Scenario


@dataclass
class AnalysisContext:
    """Everything a predicate may inspect, with cached derivations."""

    scenario: Scenario
    graph: KnowledgeGraph
    config: Config
    madhhab: str = "general"
    trace: Any = None
    _cache: dict[str, Any] = field(default_factory=dict)

    # -- mentions ---------------------------------------------------------
    def mentions(self) -> list[EntityMention]:
        return list(self.scenario.entities)

    def mention_ids(self) -> set[str]:
        if "mention_ids" not in self._cache:
            self._cache["mention_ids"] = {m.canonical for m in self.scenario.entities if m.canonical in self.graph}
        return self._cache["mention_ids"]

    def entity_matches(self, node_id: str) -> bool:
        """True when the mention is the node or a narrower kind of it."""
        node_id = node_id.lower()
        for mention in self.mention_ids():
            if mention == node_id:
                return True
            if self.graph.is_a(mention, node_id):
                return True
        return False

    def expanded_ids(self) -> set[str]:
        if "expanded" not in self._cache:
            expanded = set(self.mention_ids())
            for node_id in list(expanded):
                expanded.update(self.graph.ancestors(node_id, max_depth=5))
            self._cache["expanded"] = expanded
        return self._cache["expanded"]

    def entities_of_type(self, node_type: str) -> list[str]:
        return [node_id for node_id in self.mention_ids() if (entity := self.graph.get(node_id)) and entity.type == node_type]

    # -- properties -------------------------------------------------------
    def property_state(self, prop: str) -> TruthValue:
        """True if any mentioned entity has the property; False only if all
        mentioned entities explicitly lack it; otherwise Unknown."""
        known: list[bool] = []
        for node_id in self.expanded_ids() | self.mention_ids():
            value = self.graph.has_property(node_id, prop, default=None)
            if value is not None:
                if value:
                    return TruthValue.TRUE
                known.append(False)
        if known and len(known) >= len(self.mention_ids()):
            return TruthValue.FALSE
        return TruthValue.UNKNOWN

    def property(self, prop: str) -> Any:
        for node_id in self.mention_ids():
            value = self.graph.property_value(node_id, prop, default=None)
            if value is not None:
                return value
        return None

    def property_is_unknown(self, prop: str) -> bool:
        for node_id in self.mention_ids():
            entity = self.graph.get(node_id)
            if entity and entity.attributes.get(prop) == "unknown":
                return True
            if entity and prop not in entity.attributes:
                inherited = self.graph.property_value(node_id, prop, default=None)
                if inherited is None and entity.type in {"ingredient", "product", "food"}:
                    return True
        return False

    # -- textual signals --------------------------------------------------
    def has_any(self, markers: tuple[str, ...] | list[str] | set[str]) -> bool:
        text = self.scenario.normalized or self.scenario.text.lower()
        return any(marker in text for marker in markers)

    def attr(self, name: str, default: bool = False) -> bool:
        return bool(self.scenario.attributes.get(name, default))

    def attr_value(self, name: str, default: Any = None) -> Any:
        return self.scenario.attributes.get(name, default)

    def action_is(self, action: str) -> bool:
        wanted = action.lower()
        if self.scenario.action and self.scenario.action.lower() == wanted:
            return True
        return wanted in {a.lower() for a in self.scenario.actions}

    def object_is(self, obj: str) -> bool:
        lowered = obj.lower()
        if self.scenario.object and self.scenario.object.lower() == lowered:
            return True
        return lowered in {o.lower() for o in self.scenario.objects}

    def mode(self) -> str:
        return self.scenario.mode

    def domain(self) -> str | None:
        return self.scenario.domain

    def topic(self) -> str | None:
        return self.scenario.topic

    # -- graph helpers ----------------------------------------------------
    def related_concepts(self, depth: int = 1) -> list[str]:
        found: set[str] = set()
        for node_id in self.mention_ids():
            found.update(result.node_id for result in self.graph.bfs(node_id, depth=depth))
        return sorted(found - self.mention_ids())
