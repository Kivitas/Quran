"""Conflict resolution and precedence handling."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..constants import PERMISSIVE_RULINGS, RESTRICTIVE_RULINGS
from ..jurisprudence.rulings import Rule, RuleSet
from ..types import Ruling, Scenario
from .inference import AppliedRule, InferenceOutcome


@dataclass
class Resolution:
    ruling: Ruling
    winning_rule: Rule | None = None
    alternatives: list[dict[str, Any]] = field(default_factory=list)
    conflicts: list[dict[str, Any]] = field(default_factory=list)
    reason: str = ""
    missing: list[str] = field(default_factory=list)
    downgraded: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "ruling": self.ruling.value,
            "winning_rule": self.winning_rule.id if self.winning_rule else None,
            "alternatives": self.alternatives,
            "conflicts": self.conflicts,
            "reason": self.reason,
            "missing": list(self.missing),
            "downgraded": self.downgraded,
        }


def _polarity(rule: Rule) -> int:
    if rule.ruling in PERMISSIVE_RULINGS:
        return 1
    if rule.ruling in RESTRICTIVE_RULINGS:
        return -1
    return 0


class ConflictResolver:
    """Chooses a classification without hiding genuine disagreement."""

    def resolve(
        self,
        outcome: InferenceOutcome,
        scenario: Scenario,
        madhhab: str,
        config: Any,
        rule_set: RuleSet | None = None,
    ) -> Resolution:
        from quran.logic.expressions import predicate_names as _predicate_names

        def _rule_mentions_mode(record: AppliedRule) -> bool:
            # Does the rule's when-clause explicitly gate on the scenario mode?
            names = _predicate_names(record.rule.when)
            return "mode_is" in names or "mode_in" in names

        def _mode_matches(record: AppliedRule) -> bool:
            if not _rule_mentions_mode(record):
                return False
            # Evaluate the mode gate against the scenario mode.
            text = record.rule.when.describe()
            return scenario.mode in text

        def _alignment(record: AppliedRule) -> int:
            names = _predicate_names(record.rule.when)
            bonus = 0
            entity_ids = {m.canonical for m in scenario.entities}
            anchored = ("entity_matches" in names) or _rule_mentions_mode(record)
            if anchored and record.rule.topic and scenario.topic and record.rule.topic == scenario.topic:
                bonus += 6
            if entity_ids and (entity_ids & set(record.rule.ontology_refs)):
                bonus += 4
            if _rule_mentions_mode(record) and _mode_matches(record):
                bonus += 8
            if "entity_matches" in names or "mentioned" in names:
                bonus += 2
            # Catch-all penalty: rules with no entity anchor and no mode gate are
            # generic fallbacks and should lose to anchored/contextual rules.
            if "entity_matches" not in names and "mentioned" not in names and not _rule_mentions_mode(record):
                bonus -= 4
            return bonus

        applied = sorted(
            outcome.matched,
            key=lambda record: (
                1.0 if record.rule.scope == "override" else 0.0,
                record.rule.specificity,
                _alignment(record),
                record.rule.evidence_verification,
                record.rule.source_tier,
                float(record.rule.priority),
            ),
            reverse=True,
        )
        if not applied:
            return self._fallback(outcome, scenario)

        winner = applied[0]
        conflicts: list[dict[str, Any]] = []
        alternatives: list[dict[str, Any]] = []

        # Rules explicitly marked override take precedence, but still report the others.
        override = [record for record in applied if record.rule.scope == "override"]
        if override:
            winner = max(
                override,
                key=lambda record: (
                    record.rule.specificity,
                    _alignment(record),
                    record.rule.evidence_verification,
                    record.rule.source_tier,
                    float(record.rule.priority),
                ),
            )

        for record in applied:
            if record.rule.ruling is winner.rule.ruling:
                continue
            same_specificity = record.rule.specificity == winner.rule.specificity
            same_scope = _polarity(record.rule) == _polarity(winner.rule)
            conflict = {
                "rule": record.rule.id,
                "ruling": record.rule.ruling.value,
                "winner": winner.rule.id,
                "winner_ruling": winner.rule.ruling.value,
                "specificity": record.rule.specificity,
                "kind": "same_polarity" if same_scope else "opposing_conclusion",
                "resolved_by": None,
            }
            alternatives.append(
                {
                    "rule": record.rule.id,
                    "ruling": record.rule.ruling.value,
                    "description": record.rule.description,
                    "madhhab": ",".join(record.rule.madhhabs),
                    "specificity": record.rule.specificity,
                }
            )
            override_wins = winner.rule.scope == "override" and record.rule.scope != "override"
            if not same_scope and same_specificity and not override_wins:
                conflict["resolved_by"] = "disagreement"
                conflicts.append(conflict)
            else:
                conflict["resolved_by"] = (
                    "specificity" if record.rule.specificity < winner.rule.specificity else "precedence"
                )
                conflicts.append(conflict)

        ruling = winner.rule.ruling
        reason = (
            f"{winner.rule.id} has the strongest combined precedence "
            f"(scope={winner.rule.scope}, specificity={winner.rule.specificity}, "
            f"evidence={winner.rule.evidence_verification:.2f}, priority={winner.rule.priority})."
        )

        unresolved = [conflict for conflict in conflicts if conflict["resolved_by"] == "disagreement"]
        if unresolved:
            ruling = Ruling.DISPUTED
            reason = (
                "Rules of equal specificity reach opposing conclusions; the engine preserves the "
                "disagreement instead of choosing silently."
            )

        # Strict / unverified handling.
        downgraded = False
        if not config.allow_unverified_rules and winner.rule.evidence and not winner.rule.verified:
            ruling = Ruling.UNKNOWN
            downgraded = True
            reason = (
                f"{winner.rule.id} is the best available rule but its evidence is not verified and "
                "unverified rules are disabled in this configuration."
            )

        if config.strict_mode and winner.rule.evidence_verification < 0.5 and not downgraded:
            ruling = Ruling.DISPUTED if ruling is not Ruling.DISPUTED else ruling
            reason += " Strict mode: evidence verification is below 50%."

        return Resolution(
            ruling=ruling,
            winning_rule=winner.rule,
            alternatives=alternatives,
            conflicts=conflicts,
            reason=reason,
            missing=[item.key for item in scenario.missing_information],
            downgraded=downgraded,
        )

    def _fallback(self, outcome: InferenceOutcome, scenario: Scenario) -> Resolution:
        if scenario.missing_information:
            return Resolution(
                ruling=Ruling.INSUFFICIENT_INFORMATION,
                reason=(
                    "No rule could be applied because required facts are missing: "
                    + "; ".join(item.question for item in scenario.missing_information[:3])
                ),
                missing=[item.key for item in scenario.missing_information],
            )
        unknown = outcome.unknown_predicates
        if unknown:
            return Resolution(
                ruling=Ruling.INSUFFICIENT_INFORMATION,
                reason=(
                    "No rule could be fully evaluated; unknown predicates: " + ", ".join(unknown)
                ),
                missing=unknown,
            )
        if scenario.domain is None:
            return Resolution(
                ruling=Ruling.UNKNOWN,
                reason="No domain in the knowledge base could be matched to the question.",
            )
        return Resolution(
            ruling=Ruling.UNKNOWN,
            reason=(
                f"Domain {scenario.domain!r} was recognised but no rule matched the reconstructed scenario."
            ),
        )


def resolve_by_majority(records: list[AppliedRule]) -> Ruling:
    """Simple majority over applied rules, used only for comparison summaries."""
    if not records:
        return Ruling.UNKNOWN
    counts: dict[Ruling, int] = {}
    for record in records:
        counts[record.rule.ruling] = counts.get(record.rule.ruling, 0) + 1
    return max(counts.items(), key=lambda item: (item[1], item[0].value))[0]
