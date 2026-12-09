"""quran — a deterministic, context-aware Islamic reasoning library.

The package is named ``quran``.  ``PORK`` (Predicate-Oriented Religious Knowledge)
is the reasoning engine inside it: a rule-based, graph-backed pipeline with
three-valued logic, evidence provenance and explainable traces.  It uses no AI,
machine learning or external inference.

>>> import quran
>>> checker = quran.PORK()
>>> result = checker.check("I am writing an article about gambling.")
>>> result.ruling.value
'NOT_APPLICABLE'
"""

from __future__ import annotations

from .api import analyze, batch, check, compare
from .constants import ENGINE_NAME, ENGINE_TAGLINE, MADHHABS, __version__
from .core import PORK
from .exceptions import (
    ConfigurationError,
    InputValidationError,
    KnowledgeBaseError,
    KnowledgeGraphError,
    MadhhabNotFoundError,
    ParseError,
    QuranError,
    RuleConflictError,
    RuleNotFoundError,
    RuleValidationError,
    SerializationError,
    UnverifiedRuleError,
)
from .logic import (
    AND,
    EXISTS,
    FOR_ALL,
    IF,
    IFF,
    IMPLIES,
    NOT,
    ONLY_IF,
    OR,
    UNLESS,
    XOR,
    Predicate,
    TruthValue,
)
from .logic import parse as parse_expression
from .types import (
    ComparisonResult,
    Condition,
    ConfidenceLevel,
    EntityMention,
    Evidence,
    EvidenceType,
    Metrics,
    MissingInformation,
    RuleApplication,
    Ruling,
    Scenario,
)

__all__ = [
    "AND",
    "ComparisonResult",
    "Condition",
    "ConfidenceLevel",
    "ConfigurationError",
    "ENGINE_NAME",
    "ENGINE_TAGLINE",
    "EXISTS",
    "EntityMention",
    "Evidence",
    "EvidenceType",
    "FOR_ALL",
    "IFF",
    "IF",
    "IMPLIES",
    "InputValidationError",
    "KnowledgeBaseError",
    "KnowledgeGraphError",
    "MADHHABS",
    "MadhhabNotFoundError",
    "Metrics",
    "MissingInformation",
    "NOT",
    "ONLY_IF",
    "OR",
    "PORK",
    "ParseError",
    "Predicate",
    "QuranError",
    "Result",
    "Ruling",
    "RuleApplication",
    "RuleConflictError",
    "RuleNotFoundError",
    "RuleValidationError",
    "Scenario",
    "SerializationError",
    "TruthValue",
    "UNLESS",
    "UnverifiedRuleError",
    "XOR",
    "__version__",
    "analyze",
    "batch",
    "check",
    "compare",
    "parse_expression",
]

#: The result type is re-exported at the end to keep the import list readable.
from .types import Result  # noqa: E402  (documented public type)
