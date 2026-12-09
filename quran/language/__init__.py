"""Deterministic computational-linguistics layer."""

from __future__ import annotations

from .ambiguity import (
    AMBIGUITY_RULES,
    AmbiguityReport,
    AmbiguityRule,
    detect_ambiguities,
    detect_multi_question,
)
from .conditions import ConditionalAnalysis, ConditionalFrame, analyze_conditions, is_hypothetical
from .dependency import Dependency, DependencyGraphView, extract_dependencies
from .entities import EntityRecognizer, canonical_entity
from .grammar import Chunk, head_noun, noun_phrases, verb_phrases
from .intent import ModeEvidence, Role, activity_verbs, classify_mode, detect_actor, is_intentional
from .lemmatizer import lemmatize, lemmatize_arabic
from .multilingual import TERMS, canonicalize_terms, capabilities, supported_languages
from .negation import NegationInfo, detect_negation, is_negated_action, is_negated_ruling
from .normalizer import (
    NormalizedText,
    detect_language,
    normalize,
    normalize_arabic,
    strip_diacritics,
)
from .parser import Clause, Document, parse, segment_sentences, split_clauses
from .pronouns import Resolution, resolve_pronouns
from .quotations import QuotationAnalysis, extract_quotations, strip_quoted
from .temporal import TemporalAnalysis, TimeReference, analyze_temporal, extract_time_references
from .tokenizer import Token, TokenKind, is_question, tokenize, words

__all__ = [
    "AMBIGUITY_RULES",
    "AmbiguityReport",
    "AmbiguityRule",
    "Chunk",
    "Clause",
    "ConditionalAnalysis",
    "ConditionalFrame",
    "Dependency",
    "DependencyGraphView",
    "Document",
    "EntityRecognizer",
    "ModeEvidence",
    "NegationInfo",
    "NormalizedText",
    "QuotationAnalysis",
    "Resolution",
    "Role",
    "TERMS",
    "TemporalAnalysis",
    "TimeReference",
    "Token",
    "TokenKind",
    "activity_verbs",
    "analyze_conditions",
    "analyze_temporal",
    "canonical_entity",
    "canonicalize_terms",
    "capabilities",
    "classify_mode",
    "detect_actor",
    "detect_ambiguities",
    "detect_language",
    "detect_multi_question",
    "detect_negation",
    "extract_dependencies",
    "extract_quotations",
    "extract_time_references",
    "head_noun",
    "is_hypothetical",
    "is_intentional",
    "is_negated_action",
    "is_negated_ruling",
    "is_question",
    "lemmatize",
    "lemmatize_arabic",
    "normalize",
    "normalize_arabic",
    "noun_phrases",
    "parse",
    "resolve_pronouns",
    "segment_sentences",
    "split_clauses",
    "strip_diacritics",
    "strip_quoted",
    "supported_languages",
    "tokenize",
    "verb_phrases",
    "words",
]
