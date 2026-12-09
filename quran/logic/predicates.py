"""Predicate library: named resolvers that can be registered and inspected."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..exceptions import EvaluationError
from .operators import TruthValue

PredicateFn = Callable[..., TruthValue]


class PredicateLibrary:
    """A registry of named predicate implementations.

    Resolvers may be context-free (``lambda: TRUE``) or receive the arguments
    written in the rule expression.  PORK binds its scenario by wrapping the
    resolver in a closure, keeping this class free of domain knowledge.
    """

    def __init__(self) -> None:
        self._fns: dict[str, PredicateFn] = {}
        self._docs: dict[str, str] = {}

    def register(self, name: str, fn: PredicateFn, doc: str = "") -> PredicateFn:
        if not name.isidentifier() and not name.replace("_", "").isalnum():
            raise EvaluationError(f"Invalid predicate name {name!r}")
        self._fns[name] = fn
        self._docs[name] = doc or (fn.__doc__ or "")
        return fn

    def predicate(self, name: str, doc: str = "") -> Callable[[PredicateFn], PredicateFn]:
        def decorator(fn: PredicateFn) -> PredicateFn:
            return self.register(name, fn, doc)

        return decorator

    def resolve(self, name: str, args: tuple[Any, ...]) -> TruthValue:
        fn = self._fns.get(name)
        if fn is None:
            raise EvaluationError(f"Unknown predicate {name!r}")
        value = fn(*args)
        if not isinstance(value, TruthValue):
            raise EvaluationError(f"Predicate {name!r} returned non-truth value {value!r}")
        return value

    def __contains__(self, name: object) -> bool:
        return name in self._fns

    def names(self) -> list[str]:
        return sorted(self._fns)

    def describe(self) -> dict[str, str]:
        return dict(sorted(self._docs.items()))

    def merge(self, other: PredicateLibrary) -> None:
        for name in other.names():
            self._fns[name] = other._fns[name]
            self._docs[name] = other._docs[name]

    def as_mapping(self) -> dict[str, PredicateFn]:
        return dict(self._fns)


def predicate(name: str, doc: str = "") -> Callable[[PredicateFn], PredicateFn]:
    """Decorator for stateless predicates."""

    def decorator(fn: PredicateFn) -> PredicateFn:
        PredicateLibrary._global.register(name, fn, doc)  # type: ignore[attr-defined]
        return fn

    return decorator


PredicateLibrary._global = PredicateLibrary()  # type: ignore[attr-defined]
