"""Structured reasoning trace produced by every analysis."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TraceEntry:
    stage: str
    kind: str
    message: str
    level: int = 1
    data: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "stage": self.stage,
            "kind": self.kind,
            "message": self.message,
            "level": self.level,
            "data": self.data,
        }

    def render(self) -> str:
        return f"[{self.stage}] {self.message}"


class ReasoningTrace:
    """Ordered record of every stage, rule evaluation and decision."""

    def __init__(self, verbosity: int = 1) -> None:
        self.verbosity = verbosity
        self.entries: list[TraceEntry] = []
        self.current_stage = "init"

    def stage(self, name: str) -> None:
        self.current_stage = name
        self.record("stage", name, level=1)

    def record(self, kind: str, message: str, level: int = 1, **payload: Any) -> None:
        if level > self.verbosity:
            return
        self.entries.append(
            TraceEntry(
                stage=self.current_stage,
                kind=kind,
                message=message,
                level=level,
                data=payload,
            )
        )

    def decision(self, message: str, **payload: Any) -> None:
        self.record("decision", message, level=1, **payload)

    def detail(self, message: str, **payload: Any) -> None:
        self.record("detail", message, level=2, **payload)

    def debug(self, message: str, **payload: Any) -> None:
        self.record("debug", message, level=3, **payload)

    def stages(self) -> list[str]:
        return [entry.message for entry in self.entries if entry.kind == "stage"]

    def for_stage(self, name: str) -> list[TraceEntry]:
        return [entry for entry in self.entries if entry.stage == name]

    def to_dict(self) -> list[dict[str, Any]]:
        return [entry.to_dict() for entry in self.entries]

    def to_text(self, verbosity: int | None = None) -> str:
        limit = self.verbosity if verbosity is None else verbosity
        lines: list[str] = []
        for entry in self.entries:
            if entry.level > limit:
                continue
            if entry.kind == "stage":
                if lines:
                    lines.append("")
                lines.append(f"--- {entry.message.upper()} " + "-" * max(0, 42 - len(entry.message)))
            else:
                lines.append(f"  {entry.message}")
                data = entry.data
                if data and limit >= 2:
                    for key, value in data.items():
                        if isinstance(value, (list, tuple)):
                            value = ", ".join(str(v) for v in value)
                        lines.append(f"      {key}: {value}")
        return "\n".join(lines)

    def __len__(self) -> int:
        return len(self.entries)
