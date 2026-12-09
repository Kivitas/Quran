"""Compilation, indexing and caching.

Nothing here changes results; it only removes repeated work.  The deterministic
pipeline remains the source of truth.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

from ..jurisprudence.rulings import Rule, RuleSet


@dataclass
class RuleIndex:
    """Domain index plus a stable execution order."""

    by_domain: dict[str, list[Rule]]
    domain_ids: list[str]
    _candidate_cache: dict = field(default_factory=dict)

    @classmethod
    def compile(cls, rules: Iterable[Rule], madhhab: str = "general") -> RuleIndex:
        by_domain: dict[str, list[Rule]] = {}
        for rule in rules:
            if not rule.applies_to(madhhab):
                continue
            by_domain.setdefault(rule.domain, []).append(rule)
        for domain_rules in by_domain.values():
            # Specific rules first, then priority, then id for determinism.
            domain_rules.sort(key=lambda r: (-r.specificity, -r.priority, r.id))
        return cls(by_domain, sorted(by_domain))

    def candidates(self, domain: str | None, extra_domains: Iterable[str] = ()) -> list[Rule]:
        key = (domain, tuple(sorted({d for d in extra_domains if d})))
        cached = self._candidate_cache.get(key)
        if cached is not None:
            return list(cached)
        selected: list[Rule] = []
        wanted: set[str] = {"general"}
        if domain:
            wanted.add(domain)
        for extra in extra_domains:
            if extra:
                wanted.add(extra)
        for wanted_domain in wanted:
            selected.extend(self.by_domain.get(wanted_domain, []))
        # De-duplicate while preserving a stable order.
        seen: set[str] = set()
        unique: list[Rule] = []
        for rule in selected:
            if rule.id in seen:
                continue
            seen.add(rule.id)
            unique.append(rule)
        result = sorted(unique, key=lambda r: (-r.specificity, -r.priority, r.id))
        self._candidate_cache[key] = list(result)
        # General rules first only when specificity ties; evaluation order is stable.
        return list(result)

    def domains(self) -> list[str]:
        return list(self.domain_ids)


class AnalysisCache:
    """Small bounded LRU cache for complete results."""

    def __init__(self, capacity: int = 256) -> None:
        self.capacity = capacity
        self._store: OrderedDict[tuple, Any] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key: tuple) -> Any | None:
        value = self._store.get(key)
        if value is None:
            self.misses += 1
            return None
        self._store.move_to_end(key)
        self.hits += 1
        return value

    def put(self, key: tuple, value: Any) -> None:
        self._store[key] = value
        self._store.move_to_end(key)
        while len(self._store) > self.capacity:
            self._store.popitem(last=False)

    def clear(self) -> None:
        self._store.clear()
        self.hits = self.misses = 0

    def stats(self) -> dict[str, int]:
        return {"size": len(self._store), "capacity": self.capacity, "hits": self.hits, "misses": self.misses}


class QueryPlanner:
    """Estimates which domains are worth scanning before analysis."""

    def __init__(self, domain_registry: Any) -> None:
        self.domains = domain_registry

    def plan(self, text: str, entity_domains: Iterable[str] = ()) -> dict[str, Any]:
        scores, evidence = self.domains.score(text, entity_domains)
        ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
        return {
            "domains": [name for name, _ in ranked],
            "scores": dict(ranked),
            "evidence": evidence,
            "rule_scan_estimate": len(ranked),
        }


def memoize_rule_property(fn: Callable[[Rule], Any]) -> Callable[[Rule], Any]:
    cache: dict[str, Any] = {}

    def wrapper(rule: Rule) -> Any:
        key = rule.id
        if key not in cache:
            cache[key] = fn(rule)
        return cache[key]

    return wrapper


def precompile_rules(rules: RuleSet) -> dict[str, Any]:
    """Compile the pieces rules reuse during evaluation."""
    return {
        "rule_count": len(rules),
        "domain_count": len(rules.domains()),
        "specificity": {rule.id: rule.specificity for rule in rules.all()},
        "verified": {rule.id: rule.verified for rule in rules.all()},
    }
