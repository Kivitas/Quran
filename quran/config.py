"""Runtime configuration for the PORK engine."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

from .exceptions import ConfigurationError


@dataclass(frozen=True)
class Config:
    strict_mode: bool = False
    verbose: bool = False
    show_evidence: bool = True
    show_reasoning: bool = True
    show_disagreements: bool = True
    allow_unverified_rules: bool = True
    allow_user_rules: bool = True
    cache_enabled: bool = True
    max_rules_per_domain: int = 200
    max_trace_entries: int = 2000
    default_verbosity: int = 1
    include_disclaimers: bool = True
    fail_on_unknown_predicate: bool = False
    include_related_concepts: bool = True
    language: str = "auto"

    def __post_init__(self) -> None:
        if not 0 <= self.default_verbosity <= 3:
            raise ConfigurationError("default_verbosity must be between 0 and 3")
        if self.max_rules_per_domain <= 0:
            raise ConfigurationError("max_rules_per_domain must be positive")

    def with_overrides(self, **overrides: Any) -> Config:
        unknown = set(overrides) - set(self.__dataclass_fields__)
        if unknown:
            raise ConfigurationError(f"Unknown configuration options: {', '.join(sorted(unknown))}")
        return replace(self, **overrides)

    def to_dict(self) -> dict[str, Any]:
        return {
            field: getattr(self, field)
            for field in self.__dataclass_fields__
        }
