"""Contradiction detection between rules and between derived conclusions."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from itertools import combinations
from typing import Any, Protocol

from ..constants import PERMISSIVE_RULINGS, RESTRICTIVE_RULINGS


class RuleLike(Protocol):
    id: str
    ruling: Any
    when: Any
    domain: str
    madhhabs: Any
    specificity: int


@dataclass(frozen=True)
class Contradiction:
    left_rule: str
    right_rule: str
    kind: str
    detail: str
    resolved: bool = False
    resolution: str = ""


def ruling_polarity(ruling: Any) -> int:
    """+1 permissive, -1 restrictive, 0 indeterminate."""
    value = getattr(ruling, "value", ruling)
    try:
        from ..types import Ruling

        canonical = Ruling(str(value))
    except Exception:
        return 0
    if canonical in PERMISSIVE_RULINGS:
        return 1
    if canonical in RESTRICTIVE_RULINGS:
        return -1
    return 0


def find_contradictions(rules: Iterable[RuleLike]) -> list[Contradiction]:
    """Find rule pairs that would classify the same scenario oppositely.

    Two rules are structural candidates when they share a domain, overlap in
    madhhab scope and their condition trees describe the same predicate set.
    Whether they actually collide for a given scenario is decided by the
    inference engine, which reports live conflicts separately.
    """
    rules = list(rules)
    found: list[Contradiction] = []
    for left, right in combinations(rules, 2):
        left_domain = getattr(left, "domain", "")
        right_domain = getattr(right, "domain", "")
        if left_domain and right_domain and left_domain != right_domain:
            continue
        left_schools = set(getattr(left, "madhhabs", ()) or ())
        right_schools = set(getattr(right, "madhhabs", ()) or ())
        if left_schools and right_schools and not (left_schools & right_schools):
            continue
        if ruling_polarity(left.ruling) * ruling_polarity(right.ruling) >= 0:
            continue
        if _condition_signature(left.when) != _condition_signature(right.when):
            continue
        found.append(
            Contradiction(
                left_rule=left.id,
                right_rule=right.id,
                kind="opposite_conclusions",
                detail=(
                    f"{left.id} classifies as {_value(left.ruling)} while {right.id} "
                    f"classifies the same conditions as {_value(right.ruling)}"
                ),
            )
        )
    return found


def live_contradictions(
    applied: Iterable[tuple[str, Any, str]],
) -> list[Contradiction]:
    """Detect opposite classifications among rules that actually applied.

    ``applied`` yields ``(rule_id, ruling, madhhab)`` tuples.
    """
    by_scope: dict[str, list[tuple[str, Any]]] = {}
    for rule_id, ruling, madhhab in applied:
        by_scope.setdefault(madhhab, []).append((rule_id, ruling))
    conflicts: list[Contradiction] = []
    for madhhab, entries in by_scope.items():
        permissive = [(rid, r) for rid, r in entries if ruling_polarity(r) > 0]
        restrictive = [(rid, r) for rid, r in entries if ruling_polarity(r) < 0]
        for (left_id, left_ruling) in permissive:
            for (right_id, right_ruling) in restrictive:
                conflicts.append(
                    Contradiction(
                        left_rule=left_id,
                        right_rule=right_id,
                        kind="live_conflict",
                        detail=(
                            f"Both {left_id} ({_value(left_ruling)}) and {right_id} "
                            f"({_value(right_ruling)}) applied for scope {madhhab!r}"
                        ),
                    )
                )
    return conflicts


def _condition_signature(expr: Any) -> str:
    describe = getattr(expr, "describe", None)
    if callable(describe):
        return str(describe())
    return repr(expr)


def _value(ruling: Any) -> str:
    return str(getattr(ruling, "value", ruling))
