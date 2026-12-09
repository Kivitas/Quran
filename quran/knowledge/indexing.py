"""Indexes for fast alias and relation lookup."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field


@dataclass
class AliasIndex:
    """Maps aliases and tokens to entity ids.

    The index is also the :class:`~quran.language.entities.AliasProvider` used by
    the entity recogniser, so the two can never disagree about aliases.
    """

    _alias_to_ids: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    _token_to_ids: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    _id_to_aliases: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))

    def add(self, node_id: str, aliases: Iterable[str]) -> None:
        for alias in aliases:
            key = alias.strip().lower()
            if not key:
                continue
            self._alias_to_ids[key].add(node_id)
            self._id_to_aliases[node_id].add(key)
            for token in key.replace("-", " ").split():
                if len(token) >= 3:
                    self._token_to_ids[token].add(node_id)

    def aliases(self) -> list[tuple[str, str]]:
        return [(alias, node_id) for alias, ids in self._alias_to_ids.items() for node_id in ids]

    def lookup(self, term: str) -> list[str]:
        return sorted(self._alias_to_ids.get(term.strip().lower(), set()))

    def token_lookup(self, token: str) -> list[str]:
        return sorted(self._token_to_ids.get(token.lower(), set()))

    def aliases_of(self, node_id: str) -> list[str]:
        return sorted(self._id_to_aliases.get(node_id, set()))

    def all_aliases(self) -> list[str]:
        return sorted(self._alias_to_ids)

    def ambiguous_aliases(self) -> dict[str, list[str]]:
        return {alias: sorted(ids) for alias, ids in self._alias_to_ids.items() if len(ids) > 1}

    def size(self) -> int:
        return len(self._alias_to_ids)


@dataclass
class RelationIndex:
    """Adjacency index including inverse edges."""

    outgoing: dict[str, list[tuple[str, str, float]]] = field(default_factory=lambda: defaultdict(list))
    incoming: dict[str, list[tuple[str, str, float]]] = field(default_factory=lambda: defaultdict(list))

    def add(self, source: str, relation: str, target: str, weight: float) -> None:
        self.outgoing[source].append((relation, target, weight))
        self.incoming[target].append((relation, source, weight))

    def neighbours(self, node: str) -> list[tuple[str, str, float]]:
        return list(self.outgoing.get(node, [])) + [
            (relation, source, weight) for relation, source, weight in self.incoming.get(node, [])
        ]
