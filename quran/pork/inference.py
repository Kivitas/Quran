"""Rule inference: applicability, exceptions, forward and backward chaining."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..exceptions import UnknownPredicateError
from ..jurisprudence.rulings import Rule
from ..logic.evaluator import Evaluator
from ..logic.expressions import Expr, Predicate
from ..logic.operators import TruthValue
from ..truth import FALSE, TRUE, UNKNOWN
from .context import AnalysisContext
from .evaluator import build_resolver


@dataclass
class AppliedRule:
    rule: Rule
    result: TruthValue
    exceptions: list[tuple[str, TruthValue]] = field(default_factory=list)
    predicate_values: dict[str, TruthValue] = field(default_factory=dict)

    @property
    def defeated(self) -> bool:
        return any(value is TRUE for _, value in self.exceptions)

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule": self.rule.id,
            "ruling": self.rule.ruling.value,
            "specificity": self.rule.specificity,
            "priority": self.rule.priority,
            "scope": self.rule.scope,
            "madhhabs": list(self.rule.madhhabs),
            "exceptions": [{"expression": expr, "value": value.value} for expr, value in self.exceptions],
            "predicates": {name: value.value for name, value in self.predicate_values.items()},
        }


@dataclass
class InferenceOutcome:
    applied: list[AppliedRule] = field(default_factory=list)
    defeated: list[AppliedRule] = field(default_factory=list)
    skipped: list[tuple[str, TruthValue]] = field(default_factory=list)
    unknown_predicates: list[str] = field(default_factory=list)
    derived: list[str] = field(default_factory=list)

    @property
    def matched(self) -> list[AppliedRule]:
        return [rule for rule in self.applied if rule.result is TRUE]


class InferenceEngine:
    """Evaluates rules against one context using three-valued logic."""

    def __init__(self, context: AnalysisContext, trace: Any | None = None) -> None:
        self.context = context
        self.trace = trace or context.trace
        self._base_resolver = build_resolver(context)
        self._predicate_cache: dict[tuple[str, tuple[Any, ...]], TruthValue] = {}

        def cached_resolver(name: str, args: tuple[Any, ...]) -> TruthValue:
            key = (name, args)
            if key not in self._predicate_cache:
                self._predicate_cache[key] = self._base_resolver(name, args)
            return self._predicate_cache[key]

        self.resolver = cached_resolver
        self.evaluator = Evaluator(
            self.resolver,
            trace=self.trace,
            strict=context.config.fail_on_unknown_predicate,
        )
        self.unknown_predicates: set[str] = set()

    # -- evaluation -------------------------------------------------------
    def evaluate(self, expression: Expr) -> TruthValue:
        try:
            value = self.evaluator.evaluate(expression)
        except UnknownPredicateError as exc:
            self.unknown_predicates.add(exc.name)
            return UNKNOWN
        self._record_predicates(expression)
        return value

    def evaluate_rule(self, rule: Rule) -> AppliedRule:
        result = self.evaluate(rule.when)
        exceptions: list[tuple[str, TruthValue]] = []
        for exception in rule.exceptions:
            exceptions.append((exception.describe(), self.evaluate(exception)))
        record = AppliedRule(rule, result, exceptions, self._collect(rule.when))
        if result is TRUE and not record.defeated:
            self.context.scenario.facts[f"rule:{rule.id}"] = TRUE
            if self.trace is not None:
                self.trace.record(
                    "rule_applied",
                    f"{rule.id} applies -> {rule.ruling.value}",
                    level=1,
                    specificity=rule.specificity,
                )
        elif record.defeated:
            if self.trace is not None:
                self.trace.record("rule_exception", f"{rule.id} defeated by an exception", level=2)
        elif result is UNKNOWN:
            if self.trace is not None:
                self.trace.detail(f"{rule.id} indeterminate (unknown conditions)")
        else:
            if self.trace is not None:
                self.trace.debug(f"{rule.id} does not apply")
        return record

    def run(self, rules: list[Rule]) -> InferenceOutcome:
        outcome = InferenceOutcome()
        for rule in rules:
            record = self.evaluate_rule(rule)
            if record.defeated:
                outcome.defeated.append(record)
            elif record.result is TRUE:
                outcome.applied.append(record)
            elif record.result is UNKNOWN:
                outcome.skipped.append((rule.id, UNKNOWN))
            else:
                outcome.skipped.append((rule.id, FALSE))
        outcome.unknown_predicates = sorted(self.unknown_predicates)
        outcome.derived = self.forward_chain(rules, outcome)
        return outcome

    # -- chaining ---------------------------------------------------------
    def forward_chain(self, rules: list[Rule], outcome: InferenceOutcome) -> list[str]:
        """Derive dependency consequences from applied rules."""
        applied_ids = {record.rule.id for record in outcome.applied}
        derived: list[str] = []
        changed = True
        while changed:
            changed = False
            for rule in rules:
                if rule.id in applied_ids:
                    continue
                if rule.depends_on and not all(dep in applied_ids for dep in rule.depends_on):
                    continue
                if not rule.depends_on:
                    continue
                record = self.evaluate_rule(rule)
                if record.result is TRUE and not record.defeated:
                    outcome.applied.append(record)
                    applied_ids.add(rule.id)
                    derived.append(rule.id)
                    changed = True
        return derived

    def requirements(self, rule: Rule) -> list[dict[str, Any]]:
        """Backward chaining: report which predicates are unknown for a rule."""
        requirements: list[dict[str, Any]] = []
        for node in rule.when.walk():
            if not isinstance(node, Predicate):
                continue
            value = self.evaluator.evaluate(node)
            requirements.append(
                {
                    "predicate": node.describe(),
                    "value": value.value,
                    "missing": value is UNKNOWN,
                }
            )
        return requirements

    # -- helpers ----------------------------------------------------------
    def _collect(self, expression: Expr) -> dict[str, TruthValue]:
        values: dict[str, TruthValue] = {}
        for node in expression.walk():
            if isinstance(node, Predicate):
                key = (node.name, node.args)
                if key in self._predicate_cache:
                    values[node.describe()] = self._predicate_cache[key]
                else:
                    values[node.describe()] = self.evaluator.evaluate(node)
        return values

    def _record_predicates(self, expression: Expr) -> None:
        if self.trace is None:
            return
        for node in expression.walk():
            if isinstance(node, Predicate):
                self.trace.debug(f"predicate {node.describe()}", value=self.evaluator.evaluate(node).value)
