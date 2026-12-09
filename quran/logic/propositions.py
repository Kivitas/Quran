"""Propositions with provenance, used by chaining engines."""

from __future__ import annotations

from dataclasses import dataclass, field

from .operators import TruthValue


@dataclass(frozen=True)
class Fact:
    name: str
    value: TruthValue
    provenance: str = ""


class Proposition:
    """A mutable store of named propositions and implications.

    Implications are stored as ``(antecedent, consequent)`` pairs under the
    name of the implication itself.
    """

    def __init__(self) -> None:
        self._facts: dict[str, Fact] = {}
        self._implications: dict[str, tuple[str, str]] = {}
        self._supports: dict[str, set[str]] = {}

    def add(self, name: str, value: TruthValue, provenance: str = "") -> None:
        self._facts[name] = Fact(name, value, provenance)

    def add_implication(self, name: str, antecedent: str, consequent: str) -> None:
        self._implications[name] = (antecedent, consequent)
        self._supports.setdefault(consequent, set()).add(antecedent)

    def get(self, name: str) -> TruthValue:
        fact = self._facts.get(name)
        return fact.value if fact else TruthValue.UNKNOWN

    def fact(self, name: str) -> Fact | None:
        return self._facts.get(name)

    def supports(self, name: str) -> set[str]:
        return set(self._supports.get(name, set()))

    def implication_of(self, name: str) -> tuple[str, str] | None:
        return self._implications.get(name)

    def items(self):
        return ((name, fact.value) for name, fact in self._facts.items())

    def facts(self) -> list[Fact]:
        return list(self._facts.values())

    def __len__(self) -> int:
        return len(self._facts)


@dataclass
class PropositionStore:
    propositions: dict[str, Proposition] = field(default_factory=dict)

    def create(self, key: str) -> Proposition:
        return self.propositions.setdefault(key, Proposition())

    def merge(self, other: PropositionStore) -> None:
        for key, proposition in other.propositions.items():
            target = self.create(key)
            for fact in proposition.facts():
                target.add(fact.name, fact.value, fact.provenance)
