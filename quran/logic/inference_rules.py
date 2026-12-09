"""Classical inference rules over propositions."""

from __future__ import annotations

from dataclasses import dataclass

from ..exceptions import LogicError
from .operators import TruthValue, t_implies, t_not
from .propositions import Proposition


@dataclass(frozen=True)
class RuleOfInference:
    name: str
    premises: tuple[str, ...]
    conclusion: str
    description: str = ""


MODUS_PONENS = RuleOfInference(
    name="modus_ponens",
    premises=("P -> Q", "P"),
    conclusion="Q",
    description="Affirming the antecedent.",
)
MODUS_TOLLENS = RuleOfInference(
    name="modus_tollens",
    premises=("P -> Q", "not Q"),
    conclusion="not P",
    description="Denying the consequent.",
)
HYPOTHETICAL_SYLLOGISM = RuleOfInference(
    name="hypothetical_syllogism",
    premises=("P -> Q", "Q -> R"),
    conclusion="P -> R",
)
DISJUNCTIVE_SYLLOGISM = RuleOfInference(
    name="disjunctive_syllogism",
    premises=("P or Q", "not P"),
    conclusion="Q",
)


class InferenceEngine:
    """Forward-chaining closure over a proposition store."""

    def __init__(self, propositions: Proposition | None = None) -> None:
        self.propositions = propositions or Proposition()

    def add(self, name: str, value: TruthValue, provenance: str = "") -> None:
        self.propositions.add(name, value, provenance)

    def forward_chain(self, limit: int = 256) -> list[str]:
        """Derive implication consequences until a fixed point is reached."""
        derived: list[str] = []
        changed = True
        rounds = 0
        while changed:
            rounds += 1
            if rounds > limit:
                raise LogicError("Forward chaining exceeded iteration limit (possible cycle)")
            changed = False
            known = dict(self.propositions.items())
            for name, value in list(known.items()):
                implication = self.propositions.implication_of(name)
                if implication is None:
                    continue
                antecedent, consequent_name = implication
                if antecedent not in known:
                    continue
                antecedent_value = known[antecedent]
                derived_value = t_implies(antecedent_value, value)
                if consequent_name not in known and antecedent_value is TruthValue.TRUE:
                    self.propositions.add(consequent_name, value, f"modus ponens via {name}")
                    derived.append(consequent_name)
                    changed = True
                elif derived_value is not TruthValue.UNKNOWN and consequent_name in known:
                    existing = known[consequent_name]
                    if existing is TruthValue.UNKNOWN and derived_value is not TruthValue.UNKNOWN:
                        self.propositions.add(consequent_name, derived_value, f"implication {name}")
                        changed = True
        return derived

    def backward_chain(self, goal: str, depth: int = 1, seen: set[str] | None = None) -> list[str]:
        """Return the chain of premises required to establish ``goal``."""
        seen = seen or set()
        if goal in seen:
            return []
        seen.add(goal)
        supports = self.propositions.supports(goal)
        if not supports:
            return [goal]
        chain: list[str] = []
        for support in supports:
            chain.extend(self.backward_chain(support, depth + 1, seen))
        chain.append(goal)
        return chain


def apply_modus_ponens(antecedent: TruthValue, implication: TruthValue) -> TruthValue:
    if implication is TruthValue.FALSE:
        return t_not(antecedent) if antecedent is not TruthValue.UNKNOWN else TruthValue.UNKNOWN
    return antecedent


def apply_modus_tollens(consequent: TruthValue, consequent_negated: TruthValue) -> TruthValue:
    if consequent_negated is TruthValue.FALSE:
        return consequent
    return t_not(consequent)
