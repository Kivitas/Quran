"""Tests for the domain keyword matcher and its substring pre-check.

The pre-check in ``_term_present`` must never change a result. It only skips
regex work when the literal term is absent. These tests compare it with the
regex-only path that it replaces.
"""

from __future__ import annotations

import pytest

from quran.domains.registry import _term_pattern, _term_present, build_registry


def _regex_only(term: str, text: str) -> bool:
    if not term:
        return False
    return _term_pattern(term.lower()).search(text) is not None


TEXTS = [
    "is eating pork permissible",
    "is it permissible to work for a conventional bank",
    "i am writing an article about gambling",
    "the cricket bat is in the river bank",
    "interest in science and interest rate",
    "a date fruit and a dating app",
    "non-compete clause in an employment contract",
    "wheat bread and heat",
    "bankruptcy and banking",
    "art and cart",
]


@pytest.mark.parametrize("text", TEXTS)
def test_prefilter_matches_regex_path_for_every_keyword(text: str) -> None:
    registry = build_registry()
    for domain in registry.all():
        for term in domain.keywords:
            assert _term_present(term, text) == _regex_only(term, text), (term, text)
        for topic in domain.topics:
            for term in topic.all_terms:
                assert _term_present(term, text) == _regex_only(term, text), (term, text)


@pytest.mark.parametrize(
    ("term", "text", "expected"),
    [
        ("bank", "river bank", True),
        # Substring is present but inside a longer word, so the regex rejects it.
        ("bank", "bankruptcy", False),
        ("art", "cart", False),
        ("heat", "wheat", False),
        ("date", "candidate", False),
        # A phrase and a hyphenated term still match.
        ("interest rate", "the interest rate is high", True),
        ("non-compete", "a non-compete clause", True),
        # Case-insensitive on the term, as the registry lowercases both sides.
        ("Bank", "bank account", True),
    ],
)
def test_prefilter_known_cases(term: str, text: str, expected: bool) -> None:
    assert _term_present(term, text) is expected


def test_empty_term_never_matches() -> None:
    assert _term_present("", "anything") is False
    assert _regex_only("", "anything") is False


def test_prefilter_and_regex_agree_on_upper_text() -> None:
    # The registry passes lowercased text, but the pre-check must still agree
    # with the regex path for any input, so there is no silent case leak.
    for term in ("bank", "Bank", "interest rate"):
        for text in ("BANK", "Bank", "bank", "INTEREST RATE"):
            assert _term_present(term, text) == _regex_only(term, text), (term, text)
