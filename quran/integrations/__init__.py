"""Integrations: CLI and serialization."""

from __future__ import annotations

from .json import export_rules, import_rules, read_json, result_to_json, write_result
from .python import explain, quick, results_table

__all__ = [
    "explain",
    "export_rules",
    "import_rules",
    "quick",
    "read_json",
    "result_to_json",
    "results_table",
    "write_result",
]
