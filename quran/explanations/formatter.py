"""Rendering of results, evidence, rules and comparisons."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..constants import ENGINE_NAME, ENGINE_TAGLINE
from ..types import ComparisonResult, Result

if TYPE_CHECKING:  # pragma: no cover
    pass

WIDTH = 66


def _rule(char: str = "=") -> str:
    return char * WIDTH


def format_text(result: Result) -> str:
    lines = [
        _rule(),
        f"{ENGINE_NAME:^66}",
        f"{ENGINE_TAGLINE:^66}",
        _rule(),
        "INPUT",
        _rule("-"),
        f'"{result.query}"',
        "",
        "CONTEXT",
        _rule("-"),
    ]
    for key in ("language", "domain", "topic", "mode", "actor", "action", "object", "purpose", "temporal"):
        value = result.context.get(key)
        if value is not None and value != "":
            lines.append(f"  {key:<12} {value}")
    if result.context.get("negated"):
        lines.append(f"  {'negated':<12} True")
    if result.context.get("hypothetical"):
        lines.append(f"  {'hypothetical':<12} True")
    if result.context.get("ambiguity"):
        lines.append(f"  {'ambiguity':<12} {', '.join(result.context['ambiguity'])}")
    if result.conditions:
        lines.append("")
        lines.append("CONDITIONS")
        lines.append(_rule("-"))
        for condition in result.conditions:
            lines.append(f"  [{condition.kind}] {condition.text}")

    lines.extend(
        [
            "",
            "RESULT",
            _rule("-"),
            f"  Classification: {result.ruling.value}",
            f"  Madhhab:        {result.madhhab}",
            f"  Completeness:   {result.metrics.overall:.2f} ({result.metrics.level.value})",
            "",
            "REASONING",
            _rule("-"),
            _wrap(result.explanation, "  "),
        ]
    )

    if result.matched_rules:
        lines.extend(["", "APPLIED RULES", _rule("-")])
        for rule in result.matched_rules:
            lines.append(f"  {rule.rule_id} -> {rule.ruling.value} (specificity {rule.specificity})")
            if rule.description:
                lines.append(f"      {rule.description}")

    if result.missing_information:
        lines.extend(["", "INFORMATION REQUIRED", _rule("-")])
        for item in result.missing_information:
            lines.append(f"  - {item.question}")
            if item.affects:
                lines.append(f"      affects: {', '.join(item.affects)}")

    if result.evidence:
        lines.extend(["", "EVIDENCE", _rule("-")])
        for index, evidence_item in enumerate(result.evidence, start=1):
            status = "verified" if evidence_item.verified else "UNVERIFIED"
            lines.append(f"  [{index}] {evidence_item.type.value} — {evidence_item.reference} ({status})")
            if evidence_item.note:
                lines.append(f"      {evidence_item.note}")

    if result.alternatives:
        lines.extend(["", "ALTERNATIVES CONSIDERED", _rule("-")])
        for alternative in result.alternatives:
            lines.append(
                f"  {alternative['rule']} -> {alternative['ruling']} "
                f"(specificity {alternative['specificity']})"
            )

    if result.related_concepts:
        lines.extend(["", "RELATED CONCEPTS", _rule("-")])
        lines.append("  " + ", ".join(result.related_concepts[:20]))

    if result.disclaimers:
        lines.extend(["", "NOTES", _rule("-")])
        for disclaimer in result.disclaimers:
            lines.append(f"  - {disclaimer}")

    lines.extend(["", _rule(), "PORK REASONING COMPLETE", _rule()])
    return "\n".join(lines)


def format_explanation(result: Result, verbose: bool = False) -> str:
    if not verbose:
        return result.explanation or build_short(result)
    return format_text(result)


def build_short(result: Result) -> str:
    return f"{result.ruling.value}: {result.explanation}"


def format_rules(result: Result) -> str:
    if not result.matched_rules:
        return "No rules matched this scenario."
    lines = ["Applied rules:"]
    for rule in result.matched_rules:
        lines.append(f"- {rule.rule_id} -> {rule.ruling.value}")
        lines.append(f"    specificity={rule.specificity} priority={rule.priority} madhhab={rule.madhhab}")
        if rule.description:
            lines.append(f"    {rule.description}")
    return "\n".join(lines)


def format_conflicts(result: Result) -> str:
    if not result.conflicts:
        return "No conflicting rules were found for this scenario."
    lines = ["Conflicts:"]
    for conflict in result.conflicts:
        lines.append(
            f"- {conflict['rule']} ({conflict['ruling']}) vs {conflict['winner']} "
            f"({conflict['winner_ruling']}), resolved by {conflict['resolved_by']}"
        )
    return "\n".join(lines)


def format_evidence(result: Result) -> str:
    if not result.evidence:
        return "No evidence attached."
    lines = ["Evidence:"]
    for index, item in enumerate(result.evidence, start=1):
        status = "verified" if item.verified else "UNVERIFIED"
        lines.append(f"[{index}] {item.type.value} — {item.reference} ({status})")
        if item.note:
            lines.append(f"    {item.note}")
        if item.uri:
            lines.append(f"    {item.uri}")
    return "\n".join(lines)


def format_markdown(result: Result) -> str:
    lines = [
        f"# PORK analysis: {result.ruling.value}",
        "",
        f"**Question:** {result.query}",
        "",
        f"**Classification:** `{result.ruling.value}`  ",
        f"**Domain:** {result.domain or 'unknown'} / {result.topic or 'unknown'}  ",
        f"**Madhhab:** {result.madhhab}  ",
        f"**Evidence completeness:** {result.metrics.overall:.2f} ({result.metrics.level.value})",
        "",
        "## Explanation",
        "",
        result.explanation,
    ]
    if result.matched_rules:
        lines.extend(["", "## Applied rules", ""])
        for rule in result.matched_rules:
            lines.append(f"- `{rule.rule_id}` → **{rule.ruling.value}** — {rule.description}")
    if result.missing_information:
        lines.extend(["", "## Information required", ""])
        for missing in result.missing_information:
            lines.append(f"- {missing.question}")
    if result.evidence:
        lines.extend(["", "## Evidence", ""])
        for evidence_item in result.evidence:
            status = "verified" if evidence_item.verified else "unverified"
            lines.append(f"- **{evidence_item.type.value}** — {evidence_item.reference} ({status})")
    if result.disclaimers:
        lines.extend(["", "## Notes", ""])
        for disclaimer in result.disclaimers:
            lines.append(f"- {disclaimer}")
    return "\n".join(lines)


def format_comparison(comparison: ComparisonResult) -> str:
    lines = [
        _rule(),
        "PORK COMPARATIVE ANALYSIS",
        _rule(),
        f'Question: "{comparison.query}"',
        f"Agreement: {'yes' if comparison.agreement else 'no'}",
        f"Consensus classification: {comparison.consensus.value}",
        "",
    ]
    for school, result in comparison.results.items():
        lines.append(f"{school.upper():<10} {result.ruling.value:<24} completeness {result.metrics.overall:.2f}")
        if result.explanation:
            lines.append(f"  {_wrap(result.explanation, '  ', width=62)}")
    lines.extend(["", comparison.summary, _rule()])
    return "\n".join(lines)


def _wrap(text: str, prefix: str, width: int = WIDTH - 4) -> str:
    words = text.split()
    lines: list[str] = []
    current = prefix
    for word in words:
        if len(current) + len(word) + 1 > width:
            lines.append(current.rstrip())
            current = prefix + word + " "
        else:
            current += word + " "
    if current.strip():
        lines.append(current.rstrip())
    return "\n".join(lines)
