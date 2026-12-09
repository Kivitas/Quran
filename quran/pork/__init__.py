"""PORK: Predicate-Oriented Religious Knowledge reasoning engine."""

from __future__ import annotations

from .analyzer import Analyzer
from .context import AnalysisContext
from .engine import PORKEngine, load_default_rules
from .evaluator import available_predicates, build_resolver
from .inference import AppliedRule, InferenceEngine, InferenceOutcome
from .optimizer import AnalysisCache, QueryPlanner, RuleIndex
from .pipeline import Pipeline, PipelineState, Stage
from .reasoning_trace import ReasoningTrace, TraceEntry
from .resolver import ConflictResolver, Resolution
from .scoring import compute_metrics

__all__ = [
    "AnalysisCache",
    "AnalysisContext",
    "Analyzer",
    "AppliedRule",
    "ConflictResolver",
    "InferenceEngine",
    "InferenceOutcome",
    "PORKEngine",
    "Pipeline",
    "PipelineState",
    "QueryPlanner",
    "ReasoningTrace",
    "Resolution",
    "RuleIndex",
    "Stage",
    "TraceEntry",
    "available_predicates",
    "build_resolver",
    "compute_metrics",
    "load_default_rules",
]
