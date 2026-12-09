"""Access to the bundled, offline knowledge base."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml


def data_dir() -> Path:
    return Path(__file__).resolve().parent


def data_path(*parts: str) -> Path:
    return data_dir().joinpath(*parts)


@lru_cache(maxsize=64)
def load_yaml(relative_path: str) -> Any:
    """Load a bundled YAML document, raising a clear error when missing."""
    path = data_path(*relative_path.split("/"))
    if not path.is_file():
        from ..exceptions import KnowledgeBaseError

        raise KnowledgeBaseError(f"Bundled knowledge file not found: {relative_path}")
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def clear_cache() -> None:
    load_yaml.cache_clear()
