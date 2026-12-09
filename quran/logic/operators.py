"""Three-valued (Kleene) logic primitives.

The implementation lives in :mod:`quran.truth` so that the core data model can
use truth values without importing the whole logic package.  This module is the
public home of the operators.
"""

from __future__ import annotations

from ..truth import (
    FALSE,
    TRUE,
    UNKNOWN,
    TruthValue,
    majority,
    t_and,
    t_exists,
    t_forall,
    t_iff,
    t_implies,
    t_not,
    t_only_if,
    t_or,
    t_unless,
    t_xor,
)

__all__ = [
    "FALSE",
    "TRUE",
    "UNKNOWN",
    "TruthValue",
    "majority",
    "t_and",
    "t_exists",
    "t_forall",
    "t_iff",
    "t_implies",
    "t_not",
    "t_only_if",
    "t_or",
    "t_unless",
    "t_xor",
]
