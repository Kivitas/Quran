"""The PORK engine: orchestration of the pipeline, rules and knowledge base."""

from __future__ import annotations

import copy
from collections.abc import Iterable
from functools import lru_cache
from typing import Any

from ..config import Config
from ..constants import MADHHABS
from ..domains import registry as domain_registry
from ..domains.registry import DomainRegistry
from ..exceptions import InputValidationError, RuleValidationError
from ..jurisprudence.madhhabs import MadhhabRegistry
from ..jurisprudence.rulings import Rule, RuleSet
from ..knowledge.ontology import KnowledgeBase
from ..types import ComparisonResult, Result, Ruling, Scenario
from .analyzer import Analyzer
from .context import AnalysisContext
from .optimizer import AnalysisCache, RuleIndex
from .pipeline import Pipeline, PipelineState
from .reasoning_trace import ReasoningTrace
from .resolver import ConflictResolver


@lru_cache(maxsize=1)
def _bundled_rule_set() -> RuleSet:
    rules = RuleSet()
    rules.load_builtin()
    return rules


def load_default_rules() -> RuleSet:
    """Return an isolated copy of the bundled rule set."""
    return _bundled_rule_set().clone()


class PORKEngine:
    """Deterministic contextual reasoning engine."""

    def __init__(
        self,
        madhhab: str = "general",
        config: Config | None = None,
        *,
        knowledge: KnowledgeBase | None = None,
        rules: RuleSet | None = None,
        domains: DomainRegistry | None = None,
    ) -> None:
        self.config = config or Config()
        self._madhhabs = MadhhabRegistry()
        self.madhhab = self._madhhabs.resolve(madhhab)
        self.knowledge = knowledge or KnowledgeBase.bundled()
        self.rules = rules or load_default_rules()
        self.domains = domains or domain_registry()
        self.analyzer = Analyzer(self.knowledge.graph, self.domains)
        self.resolver = ConflictResolver()
        self.pipeline = Pipeline()
        self.trace = ReasoningTrace(verbosity=self.config.default_verbosity)
        self.cache = AnalysisCache(capacity=256)
        self._rule_version = 0
        self._rule_index = RuleIndex.compile(self.rules.all(), self.madhhab)
        self.knowledge.bind_rules(self.rules)
        self.last_context: dict[str, Any] = {}

        # Exposed sub-systems for advanced use (documented in README).
        self.parser = self.analyzer
        self.context = self.last_context

    # -- properties -------------------------------------------------------
    @property
    def rule_index(self) -> RuleIndex:
        return self._rule_index

    @property
    def logic(self):
        from .. import logic

        return logic

    @property
    def jurisprudence(self):
        from .. import jurisprudence

        return jurisprudence

    @property
    def sources(self):
        from .. import sources

        return sources

    @property
    def diagnostics(self):
        from ..explanations.diagnostics import Diagnostics

        return Diagnostics(self)

    # -- configuration ----------------------------------------------------
    def set_madhhab(self, madhhab: str) -> str:
        resolved = self._madhhabs.resolve(madhhab)
        if resolved == "general":
            self.madhhab = "general"
        else:
            self.madhhab = resolved
        self._rule_index = RuleIndex.compile(self.rules.all(), self.madhhab)
        self.cache.clear()
        return self.madhhab

    def configure(self, **options: Any) -> PORKEngine:
        self.config = self.config.with_overrides(**options)
        self.cache.clear()
        return self

    def register_rule(self, data: dict[str, Any], *, replace: bool = False) -> Rule:
        if not self.config.allow_user_rules:
            raise RuleValidationError("User-defined rules are disabled in this configuration")
        rule = self.rules.add(data, user_defined=True, replace=replace)
        self._rule_version += 1
        self._rule_index = RuleIndex.compile(self.rules.all(), self.madhhab)
        self.cache.clear()
        return rule

    def remove_rule(self, rule_id: str) -> None:
        self.rules.remove(rule_id, user_defined_only=True)
        self._rule_version += 1
        self._rule_index = RuleIndex.compile(self.rules.all(), self.madhhab)
        self.cache.clear()

    # -- analysis ---------------------------------------------------------
    def build_context(self, scenario: Scenario) -> AnalysisContext:
        return AnalysisContext(
            scenario=scenario,
            graph=self.knowledge.graph,
            config=self.config,
            madhhab=self.madhhab,
            trace=self.trace,
        )

    def check(self, query: str, verbosity: int | None = None) -> Result:
        if not isinstance(query, str):
            raise InputValidationError("Query must be a string")
        verbosity = self.config.default_verbosity if verbosity is None else max(0, min(3, int(verbosity)))
        key = self._cache_key(query, verbosity)
        if self.config.cache_enabled:
            cached = self.cache.get(key)
            if cached is not None:
                return cached
        self.trace = ReasoningTrace(verbosity=verbosity)
        state = PipelineState(query=query, engine=self, verbosity=verbosity)
        result = self.pipeline.run(state)
        self.last_context = result.context
        if self.config.cache_enabled:
            self.cache.put(key, copy.deepcopy(result))
        return result

    def check_detailed(self, query: str, verbosity: int = 2) -> Result:
        return self.check(query, verbosity=verbosity)

    def batch_check(self, queries: Iterable[str], verbosity: int | None = None) -> list[Result]:
        return [self.check(query, verbosity=verbosity) for query in queries]

    def compare(self, query: str, madhhabs: Iterable[str] | None = None) -> ComparisonResult:
        schools = list(madhhabs) if madhhabs else list(MADHHABS)
        results: dict[str, Result] = {}
        previous = self.madhhab
        try:
            for school in schools:
                self.set_madhhab(school)
                results[self.madhhab] = self.check(query, verbosity=1)
        finally:
            self.set_madhhab(previous)
        rulings = {result.ruling for result in results.values()}
        agreement = len(rulings) == 1 and Ruling.DISPUTED not in rulings
        consensus = next(iter(rulings)) if len(rulings) == 1 else Ruling.DISPUTED
        if agreement:
            summary = f"All selected schools classified the scenario as {consensus.value}."
        elif len(rulings) == 1:
            summary = (
                "All selected schools report recognised disagreement or insufficient information; "
                "the result is not a single definitive classification."
            )
        else:
            detail = ", ".join(f"{school}={result.ruling.value}" for school, result in results.items())
            summary = f"Recognised differences: {detail}."
        return ComparisonResult(query=query, results=results, consensus=consensus, agreement=agreement, summary=summary)

    # -- introspection ----------------------------------------------------
    def explain_rule(self, rule_id: str) -> dict[str, Any]:
        return self.rules.get(rule_id).to_dict()

    def get_rules(self, **filters: Any) -> list[Rule]:
        return self.rules.find(**filters)

    def validate_knowledge_base(self):
        from ..knowledge.validation import ValidationReport

        report = ValidationReport()
        for source in (self.knowledge.validate(), self.rules.validate()):
            report.issues.extend(source.issues)
        return report

    def capabilities(self) -> dict[str, Any]:
        return self.diagnostics.capabilities()

    # -- internals --------------------------------------------------------
    def _cache_key(self, query: str, verbosity: int) -> tuple:
        return (
            " ".join(query.lower().split()),
            self.madhhab,
            verbosity,
            self.config.strict_mode,
            self.config.allow_unverified_rules,
            self.config.language,
            self._rule_version,
        )

    def __repr__(self) -> str:  # pragma: no cover - convenience
        return (
            f"PORKEngine(madhhab={self.madhhab!r}, rules={len(self.rules)}, "
            f"entities={len(self.knowledge.graph)})"
        )
