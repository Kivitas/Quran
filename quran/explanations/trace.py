"""Rendering of reasoning traces."""

from __future__ import annotations

from collections.abc import Iterable

from ..pork.reasoning_trace import ReasoningTrace, TraceEntry


def render_trace(entries: Iterable[TraceEntry], verbosity: int = 2) -> str:
    trace = ReasoningTrace(verbosity=verbosity)
    trace.entries = [entry for entry in entries if entry.level <= verbosity]
    return trace.to_text(verbosity)


def stage_summary(entries: Iterable[TraceEntry]) -> list[str]:
    return [entry.message for entry in entries if entry.kind == "stage"]


def decisions(entries: Iterable[TraceEntry]) -> list[str]:
    return [entry.message for entry in entries if entry.kind == "decision"]
