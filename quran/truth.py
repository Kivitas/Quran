"""Three-valued truth primitives.

Kept at package top level so that :mod:`quran.types` can depend on truth values
without importing the whole :mod:`quran.logic` package during initialisation.
"""

from __future__ import annotations

from enum import Enum


class TruthValue(str, Enum):
    """Truth values used by the PORK inference engine."""

    TRUE = "TRUE"
    FALSE = "FALSE"
    UNKNOWN = "UNKNOWN"

    def __bool__(self) -> bool:  # pragma: no cover - guards accidental truthiness
        raise TypeError("TruthValue is three-valued; compare explicitly")

    @property
    def is_known(self) -> bool:
        return self is not TruthValue.UNKNOWN

    def invert(self) -> TruthValue:
        if self is TruthValue.TRUE:
            return TruthValue.FALSE
        if self is TruthValue.FALSE:
            return TruthValue.TRUE
        return TruthValue.UNKNOWN

    @classmethod
    def from_bool(cls, value: bool) -> TruthValue:
        return cls.TRUE if value else cls.FALSE

    def to_bool(self) -> bool | None:
        """Return a native bool, or ``None`` for unknown."""
        return {TruthValue.TRUE: True, TruthValue.FALSE: False}.get(self)

    def __str__(self) -> str:  # pragma: no cover - convenience
        return self.value


TRUE = TruthValue.TRUE
FALSE = TruthValue.FALSE
UNKNOWN = TruthValue.UNKNOWN


def t_and(*values: TruthValue) -> TruthValue:
    """Kleene conjunction: FALSE dominates, then UNKNOWN."""
    if not values:
        return TRUE
    unknown = False
    for value in values:
        if value is FALSE:
            return FALSE
        if value is UNKNOWN:
            unknown = True
    return UNKNOWN if unknown else TRUE


def t_or(*values: TruthValue) -> TruthValue:
    """Kleene disjunction: TRUE dominates, then UNKNOWN."""
    if not values:
        return FALSE
    unknown = False
    for value in values:
        if value is TRUE:
            return TRUE
        if value is UNKNOWN:
            unknown = True
    return UNKNOWN if unknown else FALSE


def t_not(value: TruthValue) -> TruthValue:
    return value.invert()


def t_xor(*values: TruthValue) -> TruthValue:
    """Exclusive or over any number of operands, UNKNOWN-propagating."""
    if any(value is UNKNOWN for value in values):
        return UNKNOWN
    return TruthValue.from_bool(sum(1 for value in values if value is TRUE) % 2 == 1)


def t_implies(antecedent: TruthValue, consequent: TruthValue) -> TruthValue:
    """Material implication ``antecedent -> consequent`` in Kleene logic."""
    return t_or(t_not(antecedent), consequent)


def t_iff(left: TruthValue, right: TruthValue) -> TruthValue:
    if UNKNOWN in (left, right):
        if left is right:
            return TRUE
        return UNKNOWN
    return TruthValue.from_bool(left is right)


def t_unless(value: TruthValue, exception: TruthValue) -> TruthValue:
    """``value unless exception`` == ``value AND NOT exception``."""
    return t_and(value, t_not(exception))


def t_only_if(value: TruthValue, condition: TruthValue) -> TruthValue:
    """``value only if condition`` == ``value -> condition``."""
    return t_implies(value, condition)


def t_forall(values: list[TruthValue]) -> TruthValue:
    return t_and(*values)


def t_exists(values: list[TruthValue]) -> TruthValue:
    return t_or(*values)


def majority(values: list[TruthValue], quorum: float = 0.5) -> TruthValue:
    """Return the majority of known values, or UNKNOWN without a quorum."""
    known = [v for v in values if v is not UNKNOWN]
    if not values or len(known) / len(values) < quorum:
        return UNKNOWN
    true_count = sum(1 for v in known if v is TRUE)
    false_count = len(known) - true_count
    if true_count == false_count:
        return UNKNOWN
    return TRUE if true_count > false_count else FALSE
