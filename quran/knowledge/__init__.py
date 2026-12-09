"""Knowledge graph, ontology and search."""

from __future__ import annotations

from .entities import Entity
from .graph import KnowledgeGraph, TraversalResult
from .indexing import AliasIndex, RelationIndex
from .ontology import KnowledgeBase, bundled_knowledge
from .relationships import INHERITANCE_RELATIONS, RELATION_WEIGHTS, Edge, RelationType
from .search import SearchEngine, SearchHit
from .taxonomy import Taxonomy, Topic
from .validation import (
    ValidationIssue,
    ValidationReport,
    validate_graph,
    validate_rules,
    validate_taxonomy,
)

__all__ = [
    "AliasIndex",
    "Edge",
    "Entity",
    "EntityRecognizer",
    "INHERITANCE_RELATIONS",
    "KnowledgeBase",
    "KnowledgeGraph",
    "RELATION_WEIGHTS",
    "RelationIndex",
    "RelationType",
    "SearchEngine",
    "SearchHit",
    "Taxonomy",
    "Topic",
    "TraversalResult",
    "ValidationIssue",
    "ValidationReport",
    "bundled_knowledge",
    "validate_graph",
    "validate_rules",
    "validate_taxonomy",
]
