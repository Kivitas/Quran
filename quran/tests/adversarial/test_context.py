"""Adversarial cases: the engine must not keyword-match a ruling."""

from __future__ import annotations

import pytest

from quran.types import Ruling

NOT_HARAM = {Ruling.HALAL, Ruling.MUBAH, Ruling.MANDUB, Ruling.NOT_APPLICABLE, Ruling.INSUFFICIENT_INFORMATION, Ruling.DISPUTED}
NON_PERMISSIVE = {Ruling.HARAM, Ruling.MAKRUH, Ruling.DISPUTED, Ruling.INSUFFICIENT_INFORMATION}


@pytest.mark.parametrize(
    "query",
    [
        "I am writing an article about gambling.",
        "I am teaching a class about why alcohol is prohibited.",
        "I am researching the history of pork consumption.",
        "I am writing a novel where a character drinks wine.",
        "I am watching a documentary about gambling.",
        "I am observing someone gambling for a study.",
        "I do not eat pork.",
        "I was told not to drink alcohol.",
        "My friend says gambling is permissible.",
        "I was forced to eat pork.",
        "I accidentally drank alcohol.",
        "Is it permissible to prevent someone from gambling?",
        "Is it permissible to discourage people from gambling?",
    ],
)
def test_non_performing_contexts_are_not_haram(checker, query):
    assert checker.check(query).ruling in NOT_HARAM


@pytest.mark.parametrize(
    "query",
    [
        "Is eating pork permissible?",
        "Is gambling permissible?",
        "I am selling alcohol.",
        "I am buying lottery tickets.",
        "I am developing software for a gambling platform.",
    ],
)
def test_direct_prohibitions_are_not_called_halal(checker, query):
    assert checker.check(query).ruling not in {Ruling.HALAL, Ruling.MUBAH}


def test_negation_of_prohibition_is_not_a_haram_act(checker):
    assert checker.check("I do not eat pork.").ruling is Ruling.NOT_APPLICABLE


def test_teaching_is_not_the_act(checker):
    result = checker.check("I am teaching children why gambling is prohibited.")
    assert result.ruling is Ruling.NOT_APPLICABLE
    assert result.domain == "education"


def test_fiction_is_not_performance(checker):
    result = checker.check("I am writing a fictional scene about drinking alcohol.")
    assert result.ruling is Ruling.NOT_APPLICABLE


def test_media_observation_is_not_performance(checker):
    result = checker.check(
        "Is watching a movie containing a haram activity equivalent to performing that activity?"
    )
    assert result.ruling is Ruling.NOT_APPLICABLE


def test_unknown_slaughter_method_requests_information(checker):
    result = checker.check(
        "Is it permissible to eat chicken from a restaurant that does not disclose its slaughtering method?"
    )
    assert result.ruling is Ruling.INSUFFICIENT_INFORMATION
    assert result.missing_information


def test_sanitiser_is_external_use(checker):
    result = checker.check("Is it permissible to use alcohol-based hand sanitiser?")
    assert result.ruling is Ruling.HALAL
    assert result.context["attributes"]["external_use"] is True


def test_interest_calculator_is_not_a_riba_contract(checker):
    result = checker.check("Is writing a Python script that calculates interest haram?")
    assert result.ruling is Ruling.DISPUTED
    assert any(rule.rule_id == "PROG_INTEREST_CALCULATOR_DISPUTED" for rule in result.matched_rules)


def test_coercion_is_excused(checker):
    result = checker.check("I was forced to eat pork.")
    assert result.ruling is Ruling.NOT_APPLICABLE
    assert result.context["mode"] == "coerced"


def test_accident_is_excused(checker):
    result = checker.check("I accidentally ate pork.")
    assert result.ruling is Ruling.NOT_APPLICABLE
    assert result.context["mode"] == "accidental"


def test_quoted_opinion_is_reported_not_adopted(checker):
    result = checker.check('My friend said "gambling is permissible".')
    assert result.ruling is Ruling.NOT_APPLICABLE


def test_bank_job_without_duties_is_insufficient(checker):
    result = checker.check("Is it permissible to work for a conventional bank?")
    assert result.ruling is Ruling.INSUFFICIENT_INFORMATION
    assert result.missing_information
