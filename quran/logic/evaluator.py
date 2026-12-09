"""Expression evaluator.

The evaluator is deliberately decoupled from the scenario model: it receives a
resolver callable and optional domain providers.  That keeps the logic layer
testable in isolation and lets PORK plug in the knowledge graph.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any, Protocol

from ..exceptions import EvaluationError, UnknownPredicateError
from .expressions import DomainRef, Expr
from .operators import TruthValue

Resolver = Callable[[str, tuple[Any, ...]], TruthValue]
DomainProvider = Callable[[str], Iterable[Any] | None]


class ResolutionTrace(Protocol):
    def record(self, kind: str, message: str, **payload: Any) -> None: ...


class Evaluator:
    """Evaluates expression trees against a predicate resolver."""

    def __init__(
        self,
        resolver: Resolver | None = None,
        domains: DomainProvider | None = None,
        trace: Any | None = None,
        strict: bool = False,
        max_depth: int = 128,
    ) -> None:
        self._resolver = resolver
        self._domains = domains
        self.variables: dict[str, Any] = {}
        self.trace = trace
        self.strict = strict
        self.max_depth = max_depth
        self._depth = 0
        self.observations: list[dict[str, Any]] = []

    # -- public API -------------------------------------------------------
    def evaluate(self, expr: Expr) -> TruthValue:
        self._depth += 1
        try:
            if self._depth > self.max_depth:
                raise EvaluationError("Maximum evaluation depth exceeded (possible cycle)")
            return expr.evaluate(self)
        finally:
            self._depth -= 1

    def resolve(self, name: str, args: tuple[Any, ...]) -> TruthValue:
        if self._resolver is None:
            raise UnknownPredicateError(name)
        try:
            value = self._resolver(name, args)
        except UnknownPredicateError:
            if self.strict:
                raise
            self.record("predicate_unknown", f"No resolver for predicate {name!r}", predicate=name)
            return TruthValue.UNKNOWN
        if not isinstance(value, TruthValue):
            raise EvaluationError(f"Resolver for {name!r} returned {value!r}, not TruthValue")
        return value

    def domain(self, over: Any) -> list[Any] | None:
        if isinstance(over, DomainRef):
            if self._domains is None:
                return None
            values = self._domains(over.name)
            return None if values is None else list(values)
        return list(over)

    def push(self, name: str, value: Any) -> None:
        self.variables[name] = value

    def pop(self, name: str) -> None:
        self.variables.pop(name, None)

    def observe(self, expr: Expr) -> None:
        """Evaluate a justification sub-expression for trace purposes only."""
        try:
            value = self.evaluate(expr)
        except EvaluationError:
            value = TruthValue.UNKNOWN
        self.observations.append({"expression": expr.describe(), "value": value.value})
        self.record("observation", f"justification {expr.describe()} -> {value.value}")

    def record(self, kind: str, message: str, **payload: Any) -> None:
        if self.trace is not None and hasattr(self.trace, "record"):
            self.trace.record(kind, message, **payload)


def evaluate(
    expr: Expr,
    resolver: Resolver,
    *,
    domains: DomainProvider | None = None,
    variables: dict[str, Any] | None = None,
    strict: bool = False,
) -> TruthValue:
    """Convenience one-shot evaluation helper."""
    evaluator = Evaluator(resolver, domains=domains, strict=strict)
    if variables:
        evaluator.variables.update(variables)
    return evaluator.evaluate(expr)
