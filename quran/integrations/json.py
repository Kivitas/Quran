"""JSON import/export helpers."""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import yaml

from ..exceptions import SerializationError
from ..jurisprudence.rulings import Rule, RuleSet
from ..types import Result


def result_to_json(result: Result, *, indent: int = 2) -> str:
    return json.dumps(result.to_dict(), indent=indent, ensure_ascii=False)


def write_result(result: Result, path: str | Path, *, indent: int = 2) -> Path:
    destination = Path(path)
    destination.write_text(result_to_json(result, indent=indent), encoding="utf-8")
    return destination


def read_json(path: str | Path) -> dict[str, Any]:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SerializationError(f"Could not read JSON from {path}: {exc}") from exc


def export_rules(rules: RuleSet, path: str | Path, *, domain: str | None = None) -> Path:
    """Export rule documents to YAML (round-trippable subset)."""
    destination = Path(path)
    selected: Iterable[Rule] = rules.find(domain=domain) if domain else rules.all()
    document = {
        "version": 1,
        "rules": [
            {
                key: value
                for key, value in rule.to_dict().items()
                if key not in {"specificity", "verified", "when"} and key != "exceptions"
            }
            | {"when": rule.when.describe(), "exceptions": [e.describe() for e in rule.exceptions]}
            for rule in selected
        ],
    }
    destination.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return destination


def import_rules(rules: RuleSet, path: str | Path, *, replace: bool = False) -> list[Rule]:
    source = Path(path)
    try:
        document = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise SerializationError(f"Could not read rules from {path}: {exc}") from exc
    return rules.load_yaml_document(document, source=str(source))
