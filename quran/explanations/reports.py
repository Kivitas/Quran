"""Human-readable explanations assembled from real result data."""

from __future__ import annotations

from ..types import Result, Ruling


def build_explanation(result: Result) -> str:
    """Generate the short explanation stored on every result."""
    parts: list[str] = []
    domain = result.domain or "unrecognised domain"
    topic = f" > {result.topic}" if result.topic else ""
    parts.append(f"Classification: {result.ruling.value} ({domain}{topic}).")

    winning = next(
        (rule for rule in result.matched_rules if rule.rule_id == _winning_id(result)),
        result.matched_rules[0] if result.matched_rules else None,
    )
    if winning is not None:
        parts.append(f"Governing rule: {winning.rule_id}. {winning.description}")

    if result.ruling is Ruling.DISPUTED:
        parts.append(
            "The evidence or the schools do not converge on one classification; the disagreement is "
            "preserved rather than resolved."
        )
    elif result.ruling is Ruling.INSUFFICIENT_INFORMATION:
        questions = [item.question for item in result.missing_information[:3]]
        if questions:
            parts.append("Required information is missing: " + " ".join(questions))
        else:
            parts.append("The facts needed for a defensible classification are not present.")
    elif result.ruling is Ruling.NOT_APPLICABLE:
        parts.append(
            "The scenario describes discussion, depiction, observation or avoidance rather than the "
            "prohibited act itself."
        )

    if result.conflicts:
        parts.append(
            f"{len(result.conflicts)} competing rule(s) were considered; see the alternatives and conflicts."
        )

    evidence_verified = sum(1 for item in result.evidence if item.verified)
    if result.evidence:
        parts.append(f"Evidence: {len(result.evidence)} reference(s), {evidence_verified} verified.")
    else:
        parts.append("No evidence references were attached to the governing rules.")

    parts.append(
        f"Evidence completeness: {result.metrics.overall:.2f} ({result.metrics.level.value}). "
        "This scores the engine's inputs, not the probability that the ruling is correct."
    )
    return " ".join(parts)


def _winning_id(result: Result) -> str | None:
    if not result.matched_rules:
        return None
    ranked = sorted(
        result.matched_rules,
        key=lambda rule: (rule.specificity, rule.priority),
        reverse=True,
    )
    return ranked[0].rule_id
