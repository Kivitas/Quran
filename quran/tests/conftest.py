"""Shared fixtures."""

from __future__ import annotations

import pytest

import quran


@pytest.fixture
def checker() -> quran.PORK:
    return quran.PORK()


@pytest.fixture
def hanafi_checker() -> quran.PORK:
    return quran.PORK(madhhab="hanafi")
