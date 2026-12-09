"""Public API, engine configuration and serialisation."""

from __future__ import annotations

import json

import pytest

import quran
from quran.exceptions import (
    ConfigurationError,
    InputValidationError,
    MadhhabNotFoundError,
    RuleConflictError,
)
from quran.types import Ruling


def test_check_returns_result(checker):
    result = checker.check("Is eating pork permissible?")
    assert result.ruling is Ruling.HARAM
    assert result.domain == "food"
    assert result.matched_rules


def test_result_has_explanation_and_metrics(checker):
    result = checker.check("Is eating pork permissible?")
    assert "HARAM" in result.explanation
    assert 0.0 <= result.metrics.overall <= 1.0
    assert result.confidence_level is not None


def test_check_is_deterministic(checker):
    first = checker.check("Is gambling permissible?")
    second = checker.check("Is gambling permissible?")
    assert first.ruling is second.ruling
    assert first.explanation == second.explanation


def test_cache_records_hits(checker):
    checker.cache.clear()
    checker.check("Is pork permissible?")
    checker.check("Is pork permissible?")
    assert checker.cache.stats()["hits"] >= 1


def test_batch_check(checker):
    results = checker.batch_check(["Is pork permissible?", "Is gambling permissible?"])
    assert len(results) == 2
    assert all(isinstance(result.ruling, Ruling) for result in results)


def test_check_rejects_non_string(checker):
    with pytest.raises(InputValidationError):
        checker.check(42)


def test_empty_query_is_rejected(checker):
    with pytest.raises(InputValidationError):
        checker.check("   ")


def test_set_madhhab(checker):
    assert checker.set_madhhab("hanbali") == "hanbali"
    assert checker.madhhab == "hanbali"
    checker.set_madhhab("general")


def test_set_unknown_madhhab_raises(checker):
    with pytest.raises(MadhhabNotFoundError):
        checker.set_madhhab("imaginary")


def test_compare_returns_each_school(checker):
    comparison = checker.compare("Is eating pork permissible?")
    assert comparison.agreement is True
    assert comparison.consensus is Ruling.HARAM
    assert {"hanafi", "maliki", "shafii", "hanbali"}.issubset(comparison.results)


def test_compare_query_preserved(checker):
    comparison = checker.compare("Is music permissible?")
    assert comparison.query == "Is music permissible?"
    assert comparison.summary


def test_register_and_remove_user_rule(checker):
    rule = checker.register_rule(
        {
            "id": "TEST_USER_RULE",
            "domain": "food",
            "topic": "test",
            "ruling": "HALAL",
            "when": 'entity_matches("pork") AND topic_is("test")',
            "description": "A test rule.",
            "priority": 900,
            "scope": "override",
        }
    )
    assert rule.id == "TEST_USER_RULE"
    assert any(item.id == "TEST_USER_RULE" for item in checker.get_rules())
    checker.remove_rule("TEST_USER_RULE")
    assert not any(item.id == "TEST_USER_RULE" for item in checker.get_rules())


def test_duplicate_user_rule_requires_replace(checker):
    data = {
        "id": "TEST_DUPLICATE",
        "domain": "food",
        "ruling": "HALAL",
        "when": 'entity_matches("pork")',
    }
    checker.register_rule(data)
    with pytest.raises(RuleConflictError):
        checker.register_rule(data)
    checker.register_rule(data, replace=True)
    checker.remove_rule("TEST_DUPLICATE")


def test_explain_rule(checker):
    payload = checker.explain_rule("FOOD_PORK_HARAM")
    assert payload["ruling"] == "HARAM"
    assert payload["domain"] == "food"


def test_capabilities(checker):
    capabilities = checker.capabilities()
    assert capabilities["deterministic"] is True
    assert capabilities["ai_or_ml"] is False
    assert capabilities["predicates"]


def test_validate_knowledge_base(checker):
    report = checker.validate_knowledge_base()
    assert hasattr(report, "issues")


def test_diagnostics_report(checker):
    text = checker.diagnostics.report()
    assert "Rules:" in text
    assert "Entities:" in text
    assert "Deterministic" in text


def test_result_to_dict_is_json_serialisable(checker):
    result = checker.check("Is gambling permissible?")
    payload = json.loads(result.to_json())
    assert payload["ruling"] == "HARAM"
    assert payload["query"]


def test_result_to_text(checker):
    text = checker.check("Is eating pork permissible?").to_text()
    assert "Classification: HARAM" in text
    assert "EVIDENCE" in text


def test_result_to_markdown(checker):
    markdown = checker.check("Is eating pork permissible?").to_markdown()
    assert markdown.startswith("# PORK analysis")
    assert "`HARAM`" in markdown


def test_explain_verbose(checker):
    text = checker.check("Is eating pork permissible?").explain(verbose=True)
    assert "APPLIED RULES" in text


def test_configure_disables_cache(checker):
    checker.configure(cache_enabled=False)
    checker.check("Is pork permissible?")
    assert checker.cache.stats()["size"] == 0
    checker.configure(cache_enabled=True)


def test_configure_rejects_unknown_option(checker):
    with pytest.raises(ConfigurationError):
        checker.configure(not_an_option=True)


def test_top_level_analyze_function():
    result = quran.analyze("Is eating pork permissible?")
    assert result.ruling is Ruling.HARAM


def test_top_level_check_function():
    assert quran.check("Is eating pork permissible?") is Ruling.HARAM


def test_comparison_to_json(checker):
    payload = json.loads(checker.compare("Is music permissible?").to_json())
    assert payload["query"] == "Is music permissible?"
    assert payload["results"]


def test_metadata_version():
    assert quran.__version__
    assert quran.ENGINE_NAME


def test_unknown_text_returns_unknown(checker):
    result = checker.check("Flurble glorp zibber?")
    assert result.ruling in {Ruling.UNKNOWN, Ruling.INSUFFICIENT_INFORMATION}
