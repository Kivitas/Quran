"""Domain taxonomy: one module per area of everyday life."""

from __future__ import annotations

from functools import lru_cache

from .base import Domain, DomainMatch, TopicSeed
from .registry import DomainRegistry, build_registry


@lru_cache(maxsize=1)
def registry() -> DomainRegistry:
    return build_registry()


def get_domain(domain_id: str) -> Domain | None:
    return registry().get(domain_id)


__all__ = ["Domain", "DomainMatch", "DomainRegistry", "TopicSeed", "build_registry", "get_domain", "registry"]
