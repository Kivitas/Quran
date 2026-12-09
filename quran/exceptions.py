"""Exception hierarchy for :mod:`quran`.

All errors raised by the library derive from :class:`QuranError`, so callers can
catch a single base class without losing the specific failure mode.
"""

from __future__ import annotations


class QuranError(Exception):
    """Base class for every error raised by the quran package."""


class ConfigurationError(QuranError):
    """Raised when an invalid configuration value is supplied."""


class MadhhabNotFoundError(QuranError):
    """Raised when an unknown jurisprudential school is requested."""

    def __init__(self, name: str, known: tuple[str, ...]) -> None:
        self.name = name
        self.known = known
        super().__init__(f"Unknown madhhab {name!r}. Known schools: {', '.join(known)}")


class InputValidationError(QuranError):
    """Raised when the analysed input is empty, non-textual or beyond limits."""


class ParseError(QuranError):
    """Raised when a logical expression or rule document cannot be parsed."""


class LogicError(QuranError):
    """Raised for malformed logical expressions or invalid truth values."""


class EvaluationError(QuranError):
    """Raised when a predicate resolver fails during evaluation."""


class UnknownPredicateError(EvaluationError):
    """Raised when a predicate has no registered implementation."""

    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"No resolver registered for predicate {name!r}")


class KnowledgeGraphError(QuranError):
    """Raised for invalid graph operations."""


class UnknownEntityError(KnowledgeGraphError):
    """Raised when a requested knowledge-graph node does not exist."""


class RuleError(QuranError):
    """Base class for rule-related failures."""


class RuleValidationError(RuleError):
    """Raised when a rule fails schema or semantic validation."""


class RuleNotFoundError(RuleError):
    """Raised when a rule id cannot be resolved."""


class RuleConflictError(RuleError):
    """Raised when registering a rule would silently replace verified material."""


class CircularDependencyError(RuleError):
    """Raised when rule dependencies form a cycle."""


class UnverifiedRuleError(RuleError):
    """Raised in strict mode when an unverified rule would influence a result."""


class KnowledgeBaseError(QuranError):
    """Raised when bundled knowledge-base data is missing or malformed."""


class SerializationError(QuranError):
    """Raised when a result cannot be serialised to the requested format."""
