"""Citation generation from evidence records."""

from __future__ import annotations

from ..types import Evidence


def citation(evidence: Evidence) -> str:
    parts = [evidence.reference]
    if evidence.note:
        parts.append(evidence.note)
    if evidence.uri:
        parts.append(evidence.uri)
    suffix = "" if evidence.verified else " (unverified)"
    return " — ".join(parts) + suffix


def bibliography(evidence: list[Evidence]) -> str:
    if not evidence:
        return "No evidence attached."
    lines = ["Evidence:"]
    for index, item in enumerate(evidence, start=1):
        lines.append(f"  [{index}] {citation(item)}")
    return "\n".join(lines)


def inline_citations(evidence: list[Evidence]) -> str:
    return ", ".join(f"[{index}]" for index in range(1, len(evidence) + 1))


def dedupe(evidence: list[Evidence]) -> list[Evidence]:
    seen: set[tuple[str, str]] = set()
    unique: list[Evidence] = []
    for item in evidence:
        key = (item.type.value, item.reference)
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique
