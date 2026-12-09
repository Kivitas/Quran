"""Explanation rendering."""

from __future__ import annotations

from .diagnostics import Diagnostics
from .formatter import (
    format_comparison,
    format_conflicts,
    format_evidence,
    format_explanation,
    format_markdown,
    format_rules,
    format_text,
)
from .reports import build_explanation
from .trace import decisions, render_trace, stage_summary

__all__ = [
    "Diagnostics",
    "build_explanation",
    "decisions",
    "format_comparison",
    "format_conflicts",
    "format_evidence",
    "format_explanation",
    "format_markdown",
    "format_rules",
    "format_text",
    "render_trace",
    "stage_summary",
]
