"""The staged PORK reasoning pipeline.

Each stage consumes structured data produced by earlier stages and appends to
the reasoning trace.  No stage is decorative: the final result is assembled from
the state this pipeline builds.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from ..constants import MAX_INPUT_LENGTH
from ..exceptions import InputValidationError
from ..jurisprudence.rulings import Rule
from ..sources.citations import dedupe
from ..types import Evidence, Result, RuleApplication, Scenario
from .inference import InferenceEngine, InferenceOutcome
from .resolver import Resolution
from .scoring import compute_metrics


@dataclass
class PipelineState:
    query: str
    engine: Any
    verbosity: int = 1
    scenario: Scenario | None = None
    domain_match: Any = None
    candidates: list[Rule] = field(default_factory=list)
    outcome: InferenceOutcome | None = None
    resolution: Resolution | None = None
    evidence: list[Evidence] = field(default_factory=list)
    metrics: Any = None
    result: Result | None = None
    related: list[str] = field(default_factory=list)


StageFn = Callable[[PipelineState], None]


class Stage:
    def __init__(self, name: str, fn: StageFn) -> None:
        self.name = name
        self.fn = fn

    def run(self, state: PipelineState) -> None:
        state.engine.trace.stage(self.name)
        self.fn(state)


def _validate(state: PipelineState) -> None:
    text = state.query
    if not isinstance(text, str):
        raise InputValidationError("Query must be a string")
    if not text.strip():
        raise InputValidationError("Query is empty")
    if len(text) > MAX_INPUT_LENGTH:
        raise InputValidationError(
            f"Query exceeds the maximum length of {MAX_INPUT_LENGTH} characters"
        )


def _analyse(state: PipelineState) -> None:
    engine = state.engine
    state.scenario = engine.analyzer.analyze(state.query, trace=engine.trace)
    state.domain_match = engine.domains.match(
        state.scenario.normalized,
        [
            domain
            for mention in state.scenario.entities
            if (entity := engine.knowledge.graph.get(mention.canonical))
            for domain in entity.domains
        ],
    )
    if state.scenario.domain is None and state.domain_match is not None:
        state.scenario.domain = state.domain_match.domain
        state.scenario.topic = state.domain_match.topic


def _knowledge(state: PipelineState) -> None:
    engine = state.engine
    scenario = state.scenario
    assert scenario is not None
    concepts: set[str] = set()
    for mention in scenario.entities:
        for result in engine.knowledge.graph.bfs(mention.canonical, depth=1):
            concepts.add(result.node_id)
    state.related = sorted(concepts - set(scenario.entity_ids()))
    engine.trace.decision(
        "related concepts: " + (", ".join(state.related[:12]) or "none")
    )


def _retrieve_rules(state: PipelineState) -> None:
    engine = state.engine
    scenario = state.scenario
    assert scenario is not None
    entity_domains: list[str] = []
    for mention in scenario.entities:
        entity = engine.knowledge.graph.get(mention.canonical)
        if entity is not None:
            entity_domains.extend(entity.domains)
    candidates = engine.rule_index.candidates(scenario.domain, entity_domains)
    state.candidates = candidates
    engine.trace.decision(
        f"retrieved {len(candidates)} candidate rules for domain {scenario.domain or 'general'}"
    )
    if engine.trace:
        engine.trace.detail("candidates: " + ", ".join(rule.id for rule in candidates[:20]))


def _infer(state: PipelineState) -> None:
    engine = state.engine
    assert state.scenario is not None
    inference = InferenceEngine(engine.build_context(state.scenario), trace=engine.trace)
    state.outcome = inference.run(state.candidates)
    matched = state.outcome.matched
    engine.trace.decision(
        f"{len(matched)} rule(s) applied, {len(state.outcome.defeated)} defeated by exceptions"
    )
    for record in matched:
        engine.trace.detail(f"applied {record.rule.id} -> {record.rule.ruling.value}")


def _exceptions(state: PipelineState) -> None:
    assert state.outcome is not None
    for record in state.outcome.defeated:
        names = [expr for expr, value in record.exceptions if value is True]
        state.engine.trace.decision(f"{record.rule.id} defeated by: {', '.join(names)}")


def _resolve(state: PipelineState) -> None:
    engine = state.engine
    assert state.scenario is not None and state.outcome is not None
    state.resolution = engine.resolver.resolve(
        state.outcome,
        state.scenario,
        engine.madhhab,
        engine.config,
        engine.rules,
    )
    engine.trace.decision(
        f"classification {state.resolution.ruling.value}: {state.resolution.reason}"
    )


def _evidence(state: PipelineState) -> None:
    scenario = state.scenario
    assert scenario is not None and state.outcome is not None
    evidence: list[Evidence] = []
    for record in state.outcome.matched:
        evidence.extend(record.rule.evidence)
    if state.resolution and state.resolution.winning_rule:
        evidence.extend(state.resolution.winning_rule.evidence)
    state.evidence = dedupe(evidence)
    verified = sum(1 for item in state.evidence if item.verified)
    state.engine.trace.decision(
        f"evidence: {len(state.evidence)} item(s), {verified} verified"
    )
    if state.evidence and verified == 0:
        state.engine.trace.decision("warning: none of the evidence is marked verified")


def _metrics(state: PipelineState) -> None:
    engine = state.engine
    assert state.scenario is not None and state.outcome is not None
    missing = list(state.scenario.missing_information)
    state.metrics = compute_metrics(
        state.scenario,
        state.outcome.matched,
        state.evidence,
        len(state.resolution.conflicts) if state.resolution else 0,
        len(state.candidates),
        bool(state.scenario.attributes.get("scholarly_disagreement")),
        missing,
    )
    engine.trace.decision(
        f"evidence completeness {state.metrics.overall:.2f} ({state.metrics.level.value})"
    )


def _classify(state: PipelineState) -> None:
    engine = state.engine
    scenario = state.scenario
    resolution = state.resolution
    assert scenario is not None and resolution is not None and state.metrics is not None
    context = {
        "language": scenario.language,
        "domain": scenario.domain,
        "topic": scenario.topic,
        "mode": scenario.mode,
        "actor": scenario.actor_kind,
        "action": scenario.action,
        "object": scenario.object,
        "purpose": scenario.purpose,
        "temporal": scenario.temporal,
        "negated": scenario.negated,
        "hypothetical": scenario.hypothetical,
        "quoted": scenario.quoted_claims,
        "ambiguity": scenario.ambiguity,
        "attributes": {
            key: value
            for key, value in scenario.attributes.items()
            if key not in {"question", "statement"}
        },
    }
    matched = [
        RuleApplication(
            rule_id=record.rule.id,
            ruling=record.rule.ruling,
            priority=record.rule.priority,
            specificity=record.rule.specificity,
            madhhab=",".join(record.rule.madhhabs),
            description=record.rule.description,
            evidence_verified=record.rule.verified,
        )
        for record in (state.outcome.matched if state.outcome else [])
    ]
    disclaimers = [
        "This is a research and educational analysis, not a fatwa or an authoritative religious ruling.",
    ]
    if state.evidence and any(not item.verified for item in state.evidence):
        disclaimers.append(
            "Some cited evidence is unverified in this build; check the references before relying on them."
        )
    if not state.evidence:
        disclaimers.append("No evidence was retrieved for this scenario.")

    state.result = Result(
        query=state.query,
        ruling=resolution.ruling,
        explanation="",
        context=context,
        conditions=list(scenario.conditions),
        evidence=state.evidence,
        alternatives=resolution.alternatives,
        reasoning_trace=list(engine.trace.entries),
        metrics=state.metrics,
        matched_rules=matched,
        conflicts=resolution.conflicts,
        missing_information=list(scenario.missing_information),
        domain=scenario.domain,
        topic=scenario.topic,
        madhhab=engine.madhhab,
        scenario=scenario,
        disclaimers=disclaimers,
        related_concepts=state.related if engine.config.include_related_concepts else [],
        notes=list(scenario.notes),
    )
    engine.trace.decision(f"final classification: {resolution.ruling.value}")


def _explain(state: PipelineState) -> None:
    from ..explanations.reports import build_explanation

    assert state.result is not None
    state.result.explanation = build_explanation(state.result)


def _audit(state: PipelineState) -> None:
    engine = state.engine
    assert state.result is not None
    limit = engine.config.max_trace_entries
    if len(state.result.reasoning_trace) > limit:
        state.result.reasoning_trace = state.result.reasoning_trace[:limit]
    engine.trace.record(
        "audit",
        f"complete: {len(state.result.matched_rules)} rule(s), "
        f"{len(state.result.evidence)} evidence item(s), "
        f"{len(state.result.reasoning_trace)} trace entries",
        level=1,
    )
    state.result.reasoning_trace = list(engine.trace.entries)[:limit]


STAGES: tuple[Stage, ...] = (
    Stage("input validation", _validate),
    Stage("linguistic analysis", _analyse),
    Stage("knowledge graph retrieval", _knowledge),
    Stage("rule retrieval", _retrieve_rules),
    Stage("logical inference", _infer),
    Stage("exception evaluation", _exceptions),
    Stage("conflict resolution", _resolve),
    Stage("evidence validation", _evidence),
    Stage("confidence calculation", _metrics),
    Stage("final classification", _classify),
    Stage("explanation generation", _explain),
    Stage("audit trail", _audit),
)


class Pipeline:
    def __init__(self, stages: tuple[Stage, ...] = STAGES) -> None:
        self.stages = stages

    def run(self, state: PipelineState) -> Result:
        for stage in self.stages:
            stage.run(state)
        if state.result is None:  # pragma: no cover - defensive
            raise RuntimeError("Pipeline completed without producing a result")
        return state.result

    def stage_names(self) -> list[str]:
        return [stage.name for stage in self.stages]
