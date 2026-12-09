"""Rule dependency graph: topological ordering, cycle and reachability checks."""

from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Iterable
from dataclasses import dataclass, field

from ..exceptions import CircularDependencyError


@dataclass
class DependencyNode:
    id: str
    depends_on: set[str] = field(default_factory=set)


class DependencyGraph:
    """Directed graph of rule dependencies.

    Edges point from a rule to the rules it depends on.  ``order()`` returns a
    topological order in which dependencies precede dependants.
    """

    def __init__(self) -> None:
        self._nodes: dict[str, DependencyNode] = {}

    def add(self, rule_id: str, depends_on: Iterable[str] = ()) -> DependencyNode:
        node = self._nodes.setdefault(rule_id, DependencyNode(rule_id))
        node.depends_on.update(depends_on)
        for dep in depends_on:
            self._nodes.setdefault(dep, DependencyNode(dep))
        return node

    def nodes(self) -> list[str]:
        return sorted(self._nodes)

    def edges(self) -> list[tuple[str, str]]:
        return sorted(
            (node.id, dep) for node in self._nodes.values() for dep in node.depends_on if dep in self._nodes
        )

    def dependencies(self, rule_id: str) -> set[str]:
        return set(self._nodes.get(rule_id, DependencyNode(rule_id)).depends_on)

    def detect_cycles(self) -> list[list[str]]:
        """Return every elementary cycle found by iterative DFS."""
        cycles: list[list[str]] = []
        colour: dict[str, int] = {node: 0 for node in self._nodes}
        stack: list[str] = []
        index: dict[str, int] = {}

        def visit(node: str) -> None:
            colour[node] = 1
            index[node] = len(stack)
            stack.append(node)
            for dep in sorted(self._nodes[node].depends_on):
                if dep not in self._nodes:
                    continue
                if colour[dep] == 1:
                    cycles.append(stack[index[dep] :] + [dep])
                elif colour[dep] == 0:
                    visit(dep)
            stack.pop()
            colour[node] = 2

        for node in sorted(self._nodes):
            if colour[node] == 0:
                visit(node)
        return cycles

    def order(self) -> list[str]:
        """Kahn topological sort; raises on cycles."""
        cycles = self.detect_cycles()
        if cycles:
            rendered = " -> ".join(cycles[0])
            raise CircularDependencyError(f"Circular rule dependency detected: {rendered}")
        indegree = {node: len(deps) for node, deps in self._dependencies_map().items()}
        dependants: dict[str, set[str]] = defaultdict(set)
        for node, deps in self._dependencies_map().items():
            for dep in deps:
                dependants[dep].add(node)
        queue = deque(sorted(node for node, degree in indegree.items() if degree == 0))
        ordered: list[str] = []
        while queue:
            node = queue.popleft()
            ordered.append(node)
            for dependant in sorted(dependants[node]):
                indegree[dependant] -= 1
                if indegree[dependant] == 0:
                    queue.append(dependant)
        if len(ordered) != len(indegree):
            raise CircularDependencyError("Cycle prevented topological ordering")
        return ordered

    def transitive_dependencies(self, rule_id: str) -> list[str]:
        seen: set[str] = set()
        queue = deque(self.dependencies(rule_id))
        while queue:
            dep = queue.popleft()
            if dep in seen or dep == rule_id:
                continue
            seen.add(dep)
            queue.extend(self.dependencies(dep))
        return sorted(seen)

    def unreachable(self, roots: Iterable[str]) -> list[str]:
        """Nodes not reachable from any root via dependant edges."""
        reverse: dict[str, set[str]] = defaultdict(set)
        for node_id, node in self._nodes.items():
            for dep in node.depends_on:
                reverse[dep].add(node_id)
        reachable: set[str] = set()
        queue = deque(roots)
        while queue:
            current = queue.popleft()
            if current in reachable:
                continue
            reachable.add(current)
            queue.extend(reverse[current])
        return sorted(set(self._nodes) - reachable)

    def _dependencies_map(self) -> dict[str, set[str]]:
        return {node.id: {dep for dep in node.depends_on if dep in self._nodes} for node in self._nodes.values()}

    def to_dict(self) -> dict[str, list[str]]:
        return {node.id: sorted(node.depends_on) for node in self._nodes.values()}
