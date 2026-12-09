"""Convenience functions for one-off analyses."""

from __future__ import annotations

from collections.abc import Iterable

from .core import PORK
from .types import ComparisonResult, Result, Ruling


def analyze(query: str, madhhab: str = "general", **options) -> Result:
    """Analyse one question with a fresh checker."""
    checker = PORK(madhhab=madhhab, **options)
    return checker.check(query)


def check(query: str, madhhab: str = "general", **options) -> Ruling:
    """Return only the classification for one question."""
    return analyze(query, madhhab=madhhab, **options).ruling


def compare(query: str, madhhabs: Iterable[str] | None = None, **options) -> ComparisonResult:
    checker = PORK(**options)
    return checker.compare(query, madhhabs=madhhabs)


def batch(queries: Iterable[str], madhhab: str = "general", **options) -> list[Result]:
    checker = PORK(madhhab=madhhab, **options)
    return checker.batch_check(queries)


__all__ = ["PORK", "analyze", "batch", "check", "compare"]
