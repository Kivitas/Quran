"""Evidence-completeness metrics (never religious probabilities)."""

from __future__ import annotations

from ..types import Evidence, Metrics, MissingInformation, Scenario
from .inference import AppliedRule


def _clamp(value: float) -> float:
    return round(min(max(value, 0.0), 1.0), 4)


def context_completeness(scenario: Scenario) -> float:
    """Fraction of the facts PORK needs that the question actually supplies."""
    checks = [
        scenario.domain is not None,
        bool(scenario.entities),
        bool(scenario.action) or bool(scenario.objects),
        scenario.mode not in ("unspecified", ""),
        scenario.actor_kind in {"self", "other"},
        not scenario.ambiguity,
        not scenario.missing_information,
    ]
    weights = [2.0, 1.5, 1.5, 1.0, 0.5, 1.0, 1.0]
    total = sum(weights)
    earned = sum(w for w, ok in zip(weights, checks, strict=False) if ok)
    return _clamp(earned / total)


def parser_reliability(scenario: Scenario) -> float:
    score = 1.0
    if scenario.language not in {"en", "ar"}:
        score -= 0.2  # term-level support only
    score -= min(0.45, 0.15 * len(scenario.ambiguity))
    score -= min(0.3, 0.1 * len(scenario.missing_information))
    if not scenario.tokens:
        score = 0.0
    if "parse_uncertain" in scenario.attributes:
        score -= 0.2
    return _clamp(score)


def rule_coverage(applied: list[AppliedRule], candidates: int) -> float:
    if not applied:
        return 0.0
    base = min(1.0, 0.55 + 0.15 * (len(applied) - 1))
    if candidates:
        base = max(base, 0.5)
    return _clamp(base)


def source_coverage(applied: list[AppliedRule], evidence: list[Evidence]) -> float:
    if not applied:
        return 0.0
    domains = {rule.rule.domain for rule in applied}
    domain_score = min(1.0, len(domains) / max(1, min(2, len(domains))))
    evidence_score = min(1.0, len(evidence) / max(2, len(applied)))
    return _clamp(0.5 * domain_score + 0.5 * evidence_score)


def evidence_verification(evidence: list[Evidence]) -> float:
    if not evidence:
        return 0.0
    return _clamp(sum(1 for item in evidence if item.verified) / len(evidence))


def scholarly_agreement(applied: list[AppliedRule], conflicts: int, disagreement: bool) -> float:
    if conflicts:
        return _clamp(1.0 / (1.0 + conflicts))
    if disagreement:
        return 0.45
    if applied and all(rule.rule.applies_to("general") for rule in applied):
        return 0.85
    return 0.7


def compute_metrics(
    scenario: Scenario,
    applied: list[AppliedRule],
    evidence: list[Evidence],
    conflicts: int,
    candidates: int,
    disagreement: bool,
    missing: list[MissingInformation],
) -> Metrics:
    metrics = Metrics(
        context_completeness=context_completeness(scenario),
        parser_reliability=parser_reliability(scenario),
        rule_coverage=rule_coverage(applied, candidates),
        source_coverage=source_coverage(applied, evidence),
        evidence_verification=evidence_verification(evidence),
        scholarly_agreement=scholarly_agreement(applied, conflicts, disagreement),
        inference_consistency=_clamp(1.0 if conflicts == 0 else 1.0 / (1 + conflicts)),
        conflict_count=conflicts,
    )
    if missing:
        metrics.notes.append(f"{len(missing)} piece(s) of information are missing.")
    if not applied:
        metrics.notes.append("No rule matched the reconstructed scenario.")
    if evidence and metrics.evidence_verification < 1.0:
        metrics.notes.append("Some evidence is unverified; see result.evidence.")
    return metrics
