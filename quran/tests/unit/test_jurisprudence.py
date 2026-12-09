"""Rules, evidence, madhhabs and jurisprudence tools."""

from __future__ import annotations

import pytest

from quran.jurisprudence.darurah import NecessityRequest, assess_necessity
from quran.jurisprudence.evidence import EvidenceResolver
from quran.jurisprudence.madhhabs import MadhhabRegistry
from quran.jurisprudence.maslahah import assess_maslahah
from quran.jurisprudence.rulings import RuleSet
from quran.pork.engine import load_default_rules


@pytest.fixture(scope="module")
def rules() -> RuleSet:
    return load_default_rules()


def test_bundled_rules_load(rules):
    assert len(rules) >= 130


def test_all_rules_validate(rules):
    report = rules.validate()
    assert not [issue for issue in report.issues if issue.severity == "error"]


def test_bundled_rules_test_known_entities(rules):
    from quran.knowledge.ontology import KnowledgeBase

    knowledge = KnowledgeBase.bundled()
    knowledge.bind_rules(rules)
    report = knowledge.validate()
    unknown = [issue for issue in report.issues if issue.code == "unknown_predicate_entity"]
    assert not unknown, [issue.message for issue in unknown]


def test_validation_flags_unknown_predicate_entity():
    from quran.jurisprudence.rulings import Rule
    from quran.knowledge.ontology import KnowledgeBase
    from quran.knowledge.validation import validate_rules
    from quran.logic.expressions import parse
    from quran.types import Ruling

    rule = Rule(
        id="TEST_GHOST_ENTITY",
        ruling=Ruling.HALAL,
        when=parse('entity_matches("not_a_real_entity")'),
        domain="general",
    )
    report = validate_rules([rule], KnowledgeBase.bundled().graph)
    assert any(
        issue.code == "unknown_predicate_entity" and "not_a_real_entity" in issue.message
        for issue in report.issues
    )


def test_rules_are_unique(rules):
    ids = [rule.id for rule in rules.all()]
    assert len(ids) == len(set(ids))


def test_rule_domains_are_known(rules):
    assert {"food", "finance", "programming", "medicine"}.issubset(set(rules.domains()))


def test_evidence_resolver_marks_known_verses_verified():
    resolver = EvidenceResolver()
    evidence = resolver.resolve("q2_173")
    assert evidence.type.value == "QURAN"
    assert evidence.verified is True


def test_evidence_resolver_rejects_unknown_reference():
    from quran.exceptions import RuleValidationError

    with pytest.raises(RuleValidationError):
        EvidenceResolver().resolve("not_a_reference")


def test_madhhab_registry_resolves_aliases():
    registry = MadhhabRegistry()
    assert registry.resolve("hanbali") == "hanbali"
    assert registry.resolve("shafi") == "shafii"


def test_madhhab_registry_rejects_unknown():
    from quran.exceptions import MadhhabNotFoundError

    with pytest.raises(MadhhabNotFoundError):
        MadhhabRegistry().resolve("imaginary")


def test_rule_specificity_and_precedence(rules):
    specific = rules.get("FOOD_PORK_HARAM")
    general = rules.get("GEN_DISCUSS_PROHIBITED")
    assert specific.specificity > 0
    assert general.specificity > 0
    assert specific.precedence_key != general.precedence_key


def test_rule_lookup_by_domain(rules):
    finance_rules = rules.find(domain="finance")
    assert finance_rules
    assert all(rule.domain == "finance" for rule in finance_rules)


def test_rule_serialisation(rules):
    payload = rules.get("FOOD_PORK_HARAM").to_dict()
    assert payload["id"] == "FOOD_PORK_HARAM"
    assert payload["when"].startswith("AND(")


def test_necessity_assessment():
    result = assess_necessity(
        NecessityRequest(
            interest="life",
            severity="critical",
            imminent=True,
            alternative_available=False,
            minimal_use=True,
            proportionality=True,
        )
    )
    assert result.permitted is True
    assert result.conditions_met


def test_maslahah_assessment():
    result = assess_maslahah(0.8, 0.1)
    assert result.net > 0
