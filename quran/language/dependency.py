"""Shallow dependency extraction from token patterns.

This is intentionally not a statistical parser: it recognises a bounded set of
subject-verb-object patterns and records the evidence for every edge.
"""

from __future__ import annotations

from dataclasses import dataclass

from .grammar import FIRST_PERSON, PREPOSITIONS, PRONOUNS, THIRD_PERSON, is_noun_like, is_verb_like
from .tokenizer import Token, tokenize


@dataclass(frozen=True)
class Dependency:
    governor: str
    dependent: str
    relation: str
    index: int = 0

    def to_dict(self) -> dict[str, object]:
        return {
            "governor": self.governor,
            "dependent": self.dependent,
            "relation": self.relation,
            "index": self.index,
        }


NOUN_STOP = PRONOUNS | PREPOSITIONS | {"the", "a", "an", "and", "or", "but", "is", "are", "was", "were", "be", "been", "being", "to", "of", "in", "for", "with", "that", "this"}


def extract_dependencies(text: str) -> list[Dependency]:
    tokens = tokenize(text)
    deps: list[Dependency] = []
    words = [t.lower for t in tokens]

    for index, token in enumerate(tokens):
        lower = token.lower
        if lower in FIRST_PERSON:
            # Find the next verb.
            for j in range(index + 1, min(index + 6, len(tokens))):
                if is_verb_like(tokens[j].lower):
                    deps.append(Dependency(tokens[j].lower, "self", "nsubj", index))
                    noun = _next_noun(tokens, j + 1)
                    if noun:
                        deps.append(Dependency(tokens[j].lower, noun, "dobj", j))
                    break
        elif lower in THIRD_PERSON:
            for j in range(index + 1, min(index + 6, len(tokens))):
                if is_verb_like(tokens[j].lower):
                    deps.append(Dependency(tokens[j].lower, "other", "nsubj", index))
                    noun = _next_noun(tokens, j + 1)
                    if noun:
                        deps.append(Dependency(tokens[j].lower, noun, "dobj", j))
                    break
        elif is_verb_like(lower):
            noun = _next_noun(tokens, index + 1)
            if noun and not any(d.governor == lower and d.relation == "dobj" for d in deps):
                deps.append(Dependency(lower, noun, "dobj", index))
        if lower in PREPOSITIONS:
            noun = _next_noun(tokens, index + 1)
            if noun:
                governor = next((w for w in reversed(words[:index]) if is_verb_like(w)), lower)
                relation = "purpose" if lower in {"for", "to"} else "prep"
                deps.append(Dependency(governor, noun, relation, index))

    # Deduplicate while preserving order.
    seen: set[tuple[str, str, str]] = set()
    unique: list[Dependency] = []
    for dep in deps:
        key = (dep.governor, dep.dependent, dep.relation)
        if key not in seen:
            seen.add(key)
            unique.append(dep)
    return unique


def _next_noun(tokens: list[Token], start: int) -> str | None:
    for token in tokens[start : start + 5]:
        lower = token.lower
        if lower in {"not", "never", "n't"}:
            continue
        if lower in DETERMINERS_SAFE:
            continue
        if is_noun_like(lower) and lower not in NOUN_STOP:
            return lower
    return None


DETERMINERS_SAFE = {"the", "a", "an", "some", "any", "this", "that", "these", "those", "my", "your", "his", "her", "our", "their"}


@dataclass
class DependencyGraphView:
    dependencies: list[Dependency]

    def subjects(self) -> list[str]:
        return [d.dependent for d in self.dependencies if d.relation == "nsubj"]

    def objects(self) -> list[str]:
        return [d.dependent for d in self.dependencies if d.relation == "dobj"]

    def purposes(self) -> list[str]:
        return [d.dependent for d in self.dependencies if d.relation == "purpose"]

    def describe(self) -> list[str]:
        return [f"{d.governor} --{d.relation}--> {d.dependent}" for d in self.dependencies]
