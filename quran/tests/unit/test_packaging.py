"""Guard the PEP 639 license metadata against regressions.

These tests build the real package metadata with setuptools (no network, no
build isolation) in a temporary copy of the project, then read the generated
``METADATA``. A test that only re-reads ``pyproject.toml`` would not catch a
build failure such as a license classifier that PEP 639 rejects.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _project_copy(target: Path) -> Path:
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy(PROJECT_ROOT / name, target / name)
    package = target / "quran"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    return target


def _build_metadata(project: Path) -> str:
    (project / "meta").mkdir()
    code = (
        "from setuptools import build_meta\n"
        "build_meta.prepare_metadata_for_build_wheel('meta', config_settings=None)\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.fail(
            "wheel metadata build failed:\n" + result.stdout + result.stderr,
        )
    metadata_dir = next((project / "meta").glob("*.dist-info"))
    return (metadata_dir / "METADATA").read_text(encoding="utf-8")


def test_pyproject_license_uses_pep639_and_no_classifier() -> None:
    text = (PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'license = "MIT"' in text
    assert 'license-files = ["LICENSE"]' in text
    assert "License ::" not in text, (
        "PEP 639 license expressions reject License :: classifiers"
    )


def test_generated_metadata_advertises_mit_license_and_author(tmp_path: Path) -> None:
    metadata = _build_metadata(_project_copy(tmp_path))
    assert "License-Expression: MIT" in metadata
    assert "License-File: LICENSE" in metadata
    assert "Author: Kivitas" in metadata
    assert "Maintainer: Kivitas" in metadata
