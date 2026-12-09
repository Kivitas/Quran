"""Python-facing convenience helpers."""

from __future__ import annotations

from collections.abc import Iterable

from ..core import PORK
from ..types import Result, Ruling


def quick(query: str, madhhab: str = "general") -> Ruling:
    """One-line classification helper."""
    return PORK(madhhab=madhhab).check(query).ruling


def explain(query: str, madhhab: str = "general") -> str:
    """One-line explanation helper."""
    return PORK(madhhab=madhhab).check(query, verbosity=2).explain(verbose=True)


def results_table(results: Iterable[Result]) -> str:
    rows = ["RULING                    DOMAIN        QUESTION"]
    for result in results:
        rows.append(f"{result.ruling.value:<25} {str(result.domain):<13} {result.query[:60]}")
    return "\n".join(rows)
