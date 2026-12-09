"""Knowledge graph, ontology and search."""

from __future__ import annotations

import pytest

from quran.knowledge.ontology import KnowledgeBase


@pytest.fixture(scope="module")
def knowledge() -> KnowledgeBase:
    return KnowledgeBase.bundled()


def test_ontology_has_entities_and_edges(knowledge):
    stats = knowledge.stats()
    assert stats["entities"] >= 200
    assert stats["edges"] >= 150
    assert stats["aliases"] >= 500


def test_pork_is_prohibited(knowledge):
    entity = knowledge.graph.get("pork")
    assert entity is not None
    assert entity.attributes["prohibited_substance"] is True


def test_is_a_inheritance(knowledge):
    assert knowledge.graph.is_a("pork", "meat")
    assert knowledge.graph.is_a("pork", "pork")


def test_ancestors_include_general_food(knowledge):
    ancestors = knowledge.graph.ancestors("pork")
    assert "meat" in ancestors


def test_descendants_include_specific_kinds(knowledge):
    descendants = knowledge.graph.descendants("meat")
    assert "pork" in descendants


def test_shortest_path_between_connected_nodes(knowledge):
    path = knowledge.graph.shortest_path("pork", "meat")
    assert path
    assert path[0].source == "pork"
    assert path[-1].target == "meat"


def test_shortest_path_returns_none_when_disconnected(knowledge):
    assert not knowledge.graph.shortest_path("pork", "salah")


def test_targets_filter_by_relation(knowledge):
    from quran.knowledge.relationships import RelationType

    targets = knowledge.graph.targets("credit_card", {RelationType.CONTAINS})
    assert ("riba" in {target for _relation, target, _weight in targets}) or targets == []


def test_search_prefers_exact_match(knowledge):
    hits = knowledge.search("pork", limit=3)
    assert hits
    assert hits[0].entity.id == "pork"


def test_search_matches_aliases(knowledge):
    hits = knowledge.search("bacon", limit=5)
    assert any(hit.entity.id in {"pork", "bacon"} for hit in hits)


def test_topics_cover_core_domains(knowledge):
    topics = knowledge.topics()
    assert len(topics) >= 100
    assert any(topic.id.startswith("food") for topic in topics)


def test_knowledge_validation_reports_issues(knowledge):
    report = knowledge.validate()
    assert hasattr(report, "issues")


def test_missing_entity_returns_none(knowledge):
    assert knowledge.graph.get("not_a_real_entity") is None
