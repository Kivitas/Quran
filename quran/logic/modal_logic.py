"""Deontic modality: how a classification behaves normatively."""

from __future__ import annotations

from enum import Enum

from .operators import TruthValue


class DeonticStatus(str, Enum):
    OBLIGATORY = "OBLIGATORY"
    FORBIDDEN = "FORBIDDEN"
    PERMITTED = "PERMITTED"
    DISCOURAGED = "DISCOURAGED"
    INDIFFERENT = "INDIFFERENT"
    DISPUTED = "DISPUTED"
    UNKNOWN = "UNKNOWN"


class ModalOperator(str, Enum):
    OBLIGATORY = "OBLIGATORY"
    PERMITTED = "PERMITTED"
    FORBIDDEN = "FORBIDDEN"
    UNKNOWN = "UNKNOWN"


def modality_of(ruling: object) -> DeonticStatus:
    value = str(getattr(ruling, "value", ruling))
    return {
        "HALAL": DeonticStatus.PERMITTED,
        "MUBAH": DeonticStatus.INDIFFERENT,
        "MANDUB": DeonticStatus.PERMITTED,
        "MUSTAHABB": DeonticStatus.PERMITTED,
        "WAJIB": DeonticStatus.OBLIGATORY,
        "FARD": DeonticStatus.OBLIGATORY,
        "HARAM": DeonticStatus.FORBIDDEN,
        "MAKRUH": DeonticStatus.DISCOURAGED,
        "MASHBOOH": DeonticStatus.UNKNOWN,
        "DISPUTED": DeonticStatus.DISPUTED,
        "UNKNOWN": DeonticStatus.UNKNOWN,
        "INSUFFICIENT_INFORMATION": DeonticStatus.UNKNOWN,
        "NOT_APPLICABLE": DeonticStatus.INDIFFERENT,
    }.get(value, DeonticStatus.UNKNOWN)


def modal_operator(status: DeonticStatus) -> ModalOperator:
    if status is DeonticStatus.OBLIGATORY:
        return ModalOperator.OBLIGATORY
    if status is DeonticStatus.FORBIDDEN:
        return ModalOperator.FORBIDDEN
    if status in (DeonticStatus.PERMITTED, DeonticStatus.DISCOURAGED, DeonticStatus.INDIFFERENT):
        return ModalOperator.PERMITTED
    return ModalOperator.UNKNOWN


def modal_truth(value: TruthValue, status: DeonticStatus) -> TruthValue:
    """Project a fact into a modal frame (used by comparative explanations)."""
    if value is TruthValue.UNKNOWN:
        return TruthValue.UNKNOWN
    if status in (DeonticStatus.UNKNOWN, DeonticStatus.DISPUTED):
        return TruthValue.UNKNOWN
    return value
