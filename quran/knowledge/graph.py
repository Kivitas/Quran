"""The knowledge graph: traversal, paths, property inheritance and subgraphs."""

from __future__ import annotations

import heapq
from collections import defaultdict, deque
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from typing import Any

from ..exceptions import KnowledgeGraphError, UnknownEntityError
from .entities import Entity
from .indexing import AliasIndex, RelationIndex
from .relationships import (
    INHERITANCE_RELATIONS,
    SYMMETRIC_RELATIONS,
    Edge,
    RelationType,
)


@dataclass
class TraversalResult:
    node_id: str
    depth: int
    path: list[str] = field(default_factory=list)
    relation_path: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.node_id,
            "depth": self.depth,
            "path": list(self.path),
            "relations": list(self.relation_path),
        }


class KnowledgeGraph:
    """Directed, weighted, typed graph of Islamic and technical concepts."""

    def __init__(self) -> None:
        self._nodes: dict[str, Entity] = {}
        self._edges: list[Edge] = []
        self._alias_index = AliasIndex()
        self._relation_index = RelationIndex()
        self._domain_index: dict[str, set[str]] = defaultdict(set)
        self._adjacency: dict[str, set[str]] = defaultdict(set)

    # -- mutation ---------------------------------------------------------
    def add_entity(self, entity: Entity) -> Entity:
        if entity.id in self._nodes:
            raise KnowledgeGraphError(f"Duplicate entity id {entity.id!r}")
        self._nodes[entity.id] = entity
        self._alias_index.add(entity.id, entity.alias_list())
        for domain in entity.domains:
            self._domain_index[domain].add(entity.id)
        return entity

    def add_edge(self, edge: Edge) -> None:
        # Allow edges to reference external vocabulary only if declared elsewhere.
        if edge.source not in self._nodes:
            raise KnowledgeGraphError(f"Edge source {edge.source!r} is not a known entity")
        if edge.target not in self._nodes:
            raise KnowledgeGraphError(f"Edge target {edge.target!r} is not a known entity")
        self._edges.append(edge)
        weight = edge.weight
        self._relation_index.add(edge.source, edge.relation.value, edge.target, weight)
        self._adjacency[edge.source].add(edge.target)
        if edge.relation in SYMMETRIC_RELATIONS:
            self._adjacency[edge.target].add(edge.source)

    # -- lookup -----------------------------------------------------------
    def __contains__(self, node_id: object) -> bool:
        return node_id in self._nodes

    def __len__(self) -> int:
        return len(self._nodes)

    def entity(self, node_id: str) -> Entity:
        node = self._nodes.get(node_id)
        if node is None:
            raise UnknownEntityError(f"Unknown entity {node_id!r}")
        return node

    def get(self, node_id: str) -> Entity | None:
        return self._nodes.get(node_id)

    def nodes(self) -> list[Entity]:
        return [self._nodes[k] for k in sorted(self._nodes)]

    def edges(self) -> list[Edge]:
        return list(self._edges)

    def aliases(self) -> list[tuple[str, str]]:
        return self._alias_index.aliases()

    def alias_index(self) -> AliasIndex:
        return self._alias_index

    def find(self, term: str) -> list[Entity]:
        """Resolve a human term to entities by id, label or alias."""
        key = term.strip().lower()
        if not key:
            return []
        ids: list[str] = []
        if key in self._nodes:
            ids = [key]
        else:
            for candidate in self._nodes.values():
                if candidate.label.lower() == key:
                    ids.append(candidate.id)
        if not ids:
            ids = self._alias_index.lookup(key)
        if not ids:
            ids = [node for node in self._nodes if key in node]
        return [self._nodes[i] for i in ids if i in self._nodes]

    def one(self, term: str) -> Entity | None:
        matches = self.find(term)
        return matches[0] if matches else None

    def entities_for_domain(self, domain: str) -> list[Entity]:
        return [self._nodes[i] for i in sorted(self._domain_index.get(domain, set()))]

    # -- traversal --------------------------------------------------------
    def neighbours(self, node_id: str, relations: Iterable[RelationType] | None = None) -> list[tuple[RelationType, str, float]]:
        if node_id not in self._nodes:
            raise UnknownEntityError(node_id)
        allowed = set(RelationType.parse(r) for r in relations) if relations else None
        result: list[tuple[RelationType, str, float]] = []
        for relation, target, weight in self._relation_index.outgoing.get(node_id, []):
            rel = RelationType.parse(relation)
            if allowed is None or rel in allowed:
                result.append((rel, target, weight))
        for relation, source, weight in self._relation_index.incoming.get(node_id, []):
            rel = RelationType.parse(relation)
            if allowed is None or rel in allowed:
                result.append((rel, source, weight))
        return sorted(result, key=lambda item: (item[1], item[0].value))

    def targets(self, node_id: str, relations: Iterable[RelationType] | None = None) -> list[tuple[RelationType, str, float]]:
        """Outgoing edges only, optionally filtered by relation type."""
        if node_id not in self._nodes:
            raise UnknownEntityError(node_id)
        allowed = {RelationType.parse(r) for r in relations} if relations else None
        return sorted(
            (
                (RelationType.parse(rel), target, weight)
                for rel, target, weight in self._relation_index.outgoing.get(node_id, [])
                if allowed is None or RelationType.parse(rel) in allowed
            ),
            key=lambda item: (item[1], item[0].value),
        )

    def bfs(self, start: str, depth: int = 2, relations: Iterable[RelationType] | None = None) -> list[TraversalResult]:
        return self._traverse(start, depth, relations, breadth_first=True)

    def dfs(self, start: str, depth: int = 2, relations: Iterable[RelationType] | None = None) -> list[TraversalResult]:
        return self._traverse(start, depth, relations, breadth_first=False)

    def _traverse(
        self,
        start: str,
        depth: int,
        relations: Iterable[RelationType] | None,
        *,
        breadth_first: bool,
    ) -> list[TraversalResult]:
        if start not in self._nodes:
            raise UnknownEntityError(start)
        if depth <= 0:
            return []
        visited: dict[str, int] = {start: 0}
        queue: deque[tuple[str, int, list[str], list[str]]] = deque([(start, 0, [start], [])])
        results: list[TraversalResult] = []
        while queue:
            node, distance, path, relation_path = queue.popleft() if breadth_first else queue.pop()
            if distance >= depth:
                continue
            for relation, neighbour, _weight in self.neighbours(node, relations):
                if neighbour in visited and visited[neighbour] <= distance + 1:
                    continue
                visited[neighbour] = distance + 1
                new_path = path + [neighbour]
                new_relations = relation_path + [relation.value]
                results.append(TraversalResult(neighbour, distance + 1, new_path, new_relations))
                queue.append((neighbour, distance + 1, new_path, new_relations))
        return sorted(results, key=lambda r: (r.depth, r.node_id))

    def related(self, term: str, depth: int = 3) -> list[TraversalResult]:
        entity = self.one(term)
        if entity is None:
            raise UnknownEntityError(term)
        return self.bfs(entity.id, depth)

    def shortest_path(self, source: str, target: str) -> list[Edge] | None:
        """Dijkstra shortest path over relation weights."""
        if source not in self._nodes or target not in self._nodes:
            raise UnknownEntityError(source if source not in self._nodes else target)
        if source == target:
            return []
        edge_lookup: dict[tuple[str, str], list[Edge]] = defaultdict(list)
        for edge in self._edges:
            edge_lookup[(edge.source, edge.target)].append(edge)
            edge_lookup[(edge.target, edge.source)].append(edge)
        distances: dict[str, float] = {source: 0.0}
        previous: dict[str, tuple[str, Edge]] = {}
        heap: list[tuple[float, str]] = [(0.0, source)]
        while heap:
            distance, node = heapq.heappop(heap)
            if node == target:
                break
            if distance > distances.get(node, float("inf")):
                continue
            for relation, neighbour, weight in self.neighbours(node):
                candidate = distance + weight
                if candidate < distances.get(neighbour, float("inf")):
                    distances[neighbour] = candidate
                    edge = next(
                        (e for e in edge_lookup[(node, neighbour)] if e.relation is relation),
                        Edge(node, relation, neighbour, weight),
                    )
                    previous[neighbour] = (node, edge)
                    heapq.heappush(heap, (candidate, neighbour))
        if target not in previous:
            return None
        path: list[Edge] = []
        current = target
        while current != source:
            prev, edge = previous[current]
            path.append(edge)
            current = prev
        return list(reversed(path))

    def explain_relationship(self, source: str, target: str) -> str:
        path = self.shortest_path(source, target)
        if not path:
            return f"No connecting relationship found between {source!r} and {target!r}."
        lines = [f"Relationship path: {path[0].source} -> {path[-1].target}"]
        for edge in path:
            direction = "--" if edge.source == source else "<-"
            lines.append(f"  {edge.source} {direction}{edge.relation.value}--> {edge.target}")
            if edge.note:
                lines.append(f"      note: {edge.note}")
        return "\n".join(lines)

    def descendants(self, node_id: str, max_depth: int = 4) -> list[str]:
        """Narrower nodes reachable along incoming inheritance edges."""
        return self._inherit(node_id, max_depth, outgoing=False)

    def ancestors(self, node_id: str, max_depth: int = 8) -> list[str]:
        """Broader nodes reachable along outgoing inheritance edges."""
        return self._inherit(node_id, max_depth, outgoing=True)

    def _inherit(self, node_id: str, max_depth: int, *, outgoing: bool) -> list[str]:
        if node_id not in self._nodes:
            raise UnknownEntityError(node_id)
        found: set[str] = set()
        queue: deque[tuple[str, int]] = deque([(node_id, 0)])
        while queue:
            node, depth = queue.popleft()
            if depth >= max_depth:
                continue
            if outgoing:
                items = [
                    (RelationType.parse(rel), target)
                    for rel, target, _ in self._relation_index.outgoing.get(node, [])
                ]
            else:
                items = [
                    (RelationType.parse(rel), source)
                    for rel, source, _ in self._relation_index.incoming.get(node, [])
                ]
            for relation, neighbour in items:
                if relation not in INHERITANCE_RELATIONS or neighbour in found:
                    continue
                found.add(neighbour)
                queue.append((neighbour, depth + 1))
        return sorted(found)

    def is_a(self, node_id: str, ancestor: str) -> bool:
        return node_id == ancestor or ancestor in self.ancestors(node_id)

    def has_property(self, node_id: str, prop: str, default: bool | None = None) -> bool | None:
        """Look up a boolean property, inheriting along IS_A edges only."""
        entity = self.get(node_id)
        if entity is None:
            return default
        if prop in entity.attributes:
            value = entity.attributes[prop]
            if isinstance(value, bool):
                return value
        for parent in self.ancestors(node_id, max_depth=6):
            parent_entity = self.get(parent)
            if parent_entity and prop in parent_entity.attributes:
                value = parent_entity.attributes[prop]
                if isinstance(value, bool):
                    return value
        return default

    def property_value(self, node_id: str, prop: str, default: Any = None) -> Any:
        entity = self.get(node_id)
        if entity is None:
            return default
        if prop in entity.attributes:
            return entity.attributes[prop]
        for parent in self.ancestors(node_id, max_depth=3):
            parent_entity = self.get(parent)
            if parent_entity and prop in parent_entity.attributes:
                return parent_entity.attributes[prop]
        return default

    def subgraph(self, node_id: str, radius: int = 2) -> tuple[list[Entity], list[Edge]]:
        if node_id not in self._nodes:
            raise UnknownEntityError(node_id)
        selected = {node_id} | {r.node_id for r in self.bfs(node_id, radius)}
        entities = [self._nodes[n] for n in sorted(selected)]
        edges = [e for e in self._edges if e.source in selected and e.target in selected]
        return entities, edges

    def cycles(self) -> list[list[str]]:
        """Detect directed cycles in the graph."""
        cycles: list[list[str]] = []
        colour: dict[str, int] = {node: 0 for node in self._nodes}
        stack: list[str] = []
        position: dict[str, int] = {}

        def visit(node: str) -> None:
            colour[node] = 1
            position[node] = len(stack)
            stack.append(node)
            for neighbour in sorted(self._adjacency.get(node, set())):
                if colour.get(neighbour) == 1:
                    cycles.append(stack[position[neighbour] :] + [neighbour])
                elif colour.get(neighbour, 0) == 0:
                    visit(neighbour)
            stack.pop()
            colour[node] = 2

        for node in sorted(self._nodes):
            if colour[node] == 0:
                visit(node)
        return cycles

    def iter_edges(self) -> Iterator[Edge]:
        return iter(self._edges)

    def stats(self) -> dict[str, Any]:
        relation_counts: dict[str, int] = defaultdict(int)
        for edge in self._edges:
            relation_counts[edge.relation.value] += 1
        return {
            "entities": len(self._nodes),
            "edges": len(self._edges),
            "aliases": self._alias_index.size(),
            "domains": len(self._domain_index),
            "relation_counts": dict(sorted(relation_counts.items())),
            "cycles": len(self.cycles()),
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "entities": [node.to_dict() for node in self.nodes()],
            "relations": [edge.to_dict() for edge in self._edges],
            "stats": self.stats(),
        }
