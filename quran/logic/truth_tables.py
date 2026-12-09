"""Exhaustive truth tables for every three-valued operator.

The tables are generated from the operator implementations themselves, so a
test can assert that the two agree.
"""

from __future__ import annotations

from collections.abc import Callable
from itertools import product

from .expressions import AND, IFF, IMPLIES, ONLY_IF, OR, UNLESS, XOR, Const
from .operators import TruthValue, t_and, t_iff, t_implies, t_not, t_only_if, t_or, t_unless, t_xor

VALUES = (TruthValue.TRUE, TruthValue.FALSE, TruthValue.UNKNOWN)


class ConstantResolver:
    def __init__(self, values: dict[str, TruthValue]) -> None:
        self.values = values

    def __call__(self, name: str, args: tuple) -> TruthValue:
        return self.values.get(name, TruthValue.UNKNOWN)


def _eval(expr, values: dict[str, TruthValue]) -> TruthValue:
    from .evaluator import Evaluator

    return Evaluator(ConstantResolver(values)).evaluate(expr)


def _const(value: TruthValue):
    return Const(value)


def unary_table() -> dict[str, dict[str, str]]:
    return {
        "NOT": {
            value.value: t_not(value).value
            for value in VALUES
        }
    }


def binary_table(name: str) -> dict[tuple[str, str], str]:
    operators: dict[str, Callable[[TruthValue, TruthValue], TruthValue]] = {
        "AND": t_and,
        "OR": t_or,
        "XOR": t_xor,
        "IMPLIES": t_implies,
        "IFF": t_iff,
        "UNLESS": t_unless,
        "ONLY_IF": t_only_if,
    }
    fn = operators[name]
    return {(a.value, b.value): fn(a, b).value for a, b in product(VALUES, repeat=2)}


def _expr(name: str, a: TruthValue, b: TruthValue):
    x, y = _const(a), _const(b)
    return {
        "AND": AND(x, y),
        "OR": OR(x, y),
        "XOR": XOR(x, y),
        "IMPLIES": IMPLIES(x, y),
        "IFF": IFF(x, y),
        "UNLESS": UNLESS(x, y),
        "ONLY_IF": ONLY_IF(x, y),
    }[name]


def expression_table(name: str) -> dict[tuple[str, str], str]:
    """Evaluate the table through expression objects rather than primitives."""
    result = {}
    for a, b in product(VALUES, repeat=2):
        result[(a.value, b.value)] = _eval(_expr(name, a, b), {}).value
    return result


TRUTH_TABLES: dict[str, dict] = {
    "NOT": unary_table()["NOT"],
    **{name: binary_table(name) for name in ("AND", "OR", "XOR", "IMPLIES", "IFF", "UNLESS", "ONLY_IF")},
}


def format_table(name: str) -> str:
    """Render a truth table as plain text (used by ``quran diagnostics``)."""
    if name.upper() == "NOT":
        return "NOT\n" + "\n".join(f"  {k:<7} -> {v}" for k, v in TRUTH_TABLES["NOT"].items())
    rows = ["A        B        -> RESULT"]
    for (a, b), result in TRUTH_TABLES[name.upper()].items():
        rows.append(f"{a:<8} {b:<8} -> {result}")
    return "\n".join(rows)
