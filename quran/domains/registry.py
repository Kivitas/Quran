"""Domain registry and deterministic domain/topic matching."""

from __future__ import annotations

import re
from collections.abc import Iterable
from functools import lru_cache

from ..knowledge.taxonomy import Taxonomy, Topic
from .base import Domain, DomainMatch, TopicSeed


class DomainRegistry:
    """Scores domains and topics from weighted keyword evidence."""

    def __init__(self, domains: Iterable[Domain] = ()) -> None:
        self._domains: dict[str, Domain] = {}
        for domain in domains:
            self.register(domain)

    def register(self, domain: Domain) -> None:
        if domain.id in self._domains:
            raise ValueError(f"Duplicate domain id {domain.id!r}")
        self._domains[domain.id] = domain

    def get(self, domain_id: str) -> Domain | None:
        return self._domains.get(domain_id)

    def all(self) -> list[Domain]:
        return [self._domains[k] for k in sorted(self._domains)]

    def ids(self) -> list[str]:
        return sorted(self._domains)

    def topics(self, domain_id: str) -> list[TopicSeed]:
        domain = self._domains.get(domain_id)
        return list(domain.topics) if domain else []

    def rules_files(self) -> list[str]:
        return sorted({d.rules for d in self._domains.values() if d.rules})

    def score(self, text: str, entity_domains: Iterable[str] = ()) -> tuple[dict[str, float], dict[str, list[str]]]:
        lower = text.lower()
        scores: dict[str, float] = {}
        evidence: dict[str, list[str]] = {}
        for domain in self._domains.values():
            score = 0.0
            matched: list[str] = []
            for term in domain.keywords:
                if _term_present(term, lower):
                    weight = 1.0 + 0.35 * (len(term.split()) - 1)
                    score += weight
                    matched.append(term)
            for topic in domain.topics:
                for term in topic.all_terms:
                    if _term_present(term, lower):
                        score += 0.9 + 0.25 * (len(term.split()) - 1)
                        matched.append(term)
                        break
            for entity_domain in entity_domains:
                if entity_domain == domain.id:
                    score += 1.5
                    matched.append(f"ontology:{domain.id}")
            if score:
                scores[domain.id] = round(score, 3)
                evidence[domain.id] = sorted(set(matched))
        return scores, evidence

    def match(
        self,
        text: str,
        entity_domains: Iterable[str] = (),
        *,
        explicit_topic: str | None = None,
    ) -> DomainMatch | None:
        scores, evidence = self.score(text, entity_domains)
        if not scores:
            return None
        ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
        domain_id, score = ranked[0]
        runner_up = ranked[1][0] if len(ranked) > 1 else None
        runner_score = ranked[1][1] if len(ranked) > 1 else 0.0
        topic = explicit_topic or self.best_topic(domain_id, text)
        return DomainMatch(
            domain=domain_id,
            topic=topic,
            score=score,
            runner_up=runner_up,
            margin=round(score - runner_score, 3),
            matched_terms=evidence.get(domain_id, []),
        )

    def best_topic(self, domain_id: str, text: str) -> str | None:
        domain = self._domains.get(domain_id)
        if domain is None:
            return None
        lower = text.lower()
        best: tuple[float, str] | None = None
        for topic in domain.topics:
            hits = [term for term in topic.all_terms if _term_present(term, lower)]
            if not hits:
                continue
            score = sum(1.0 + 0.5 * (len(term.split()) - 1) for term in hits)
            candidate = (score, topic.id)
            if best is None or candidate[0] > best[0]:
                best = candidate
        return best[1] if best else None

    def topic_label(self, domain_id: str, topic_id: str) -> str:
        domain = self._domains.get(domain_id)
        if not domain:
            return topic_id
        for topic in domain.topics:
            if topic.id == topic_id:
                return topic.label
        return topic_id

    def taxonomy(self) -> Taxonomy:
        taxonomy = Taxonomy()
        for domain in self.all():
            taxonomy.add(
                Topic(
                    id=domain.id,
                    label=domain.label,
                    parent=domain.parent,
                    aliases=domain.aliases,
                    domains=(domain.id,),
                )
            )
            for topic in domain.topics:
                node_id = topic.id if "." in topic.id else f"{domain.id}.{topic.id}"
                parent = topic.parent or domain.id
                if "." not in parent and parent != domain.id:
                    parent = f"{domain.id}.{parent}"
                taxonomy.add(
                    Topic(
                        id=node_id,
                        label=topic.label,
                        parent=parent,
                        aliases=topic.aliases,
                        domains=(domain.id,),
                    )
                )
        return taxonomy

    def describe(self) -> str:
        lines = []
        for domain in self.all():
            lines.append(f"{domain.label} ({domain.id}) — {len(domain.topics)} topics")
            lines.append(f"  {domain.description}")
        return "\n".join(lines)


@lru_cache(maxsize=8192)
def _term_pattern(term: str) -> re.Pattern[str]:
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term.lower()) + r"(?![A-Za-z0-9])")


def _term_present(term: str, text: str) -> bool:
    if not term:
        return False
    lowered = term.lower()
    # A word-boundary match needs the plain substring, so this cheap check skips
    # most regex work when the term is absent.
    if lowered not in text:
        return False
    return _term_pattern(lowered).search(text) is not None


def build_registry() -> DomainRegistry:
    """Instantiate the registry with every bundled domain module."""
    from . import (
        business,
        clothing,
        communication,
        cybersecurity,
        daily_life,
        education,
        employment,
        entertainment,
        environment,
        ethics,
        family,
        finance,
        food,
        hygiene,
        law,
        medicine,
        politics,
        programming,
        relationships,
        social_media,
        sports,
        technology,
        transportation,
        travel,
        worship,
    )

    modules = (
        food,
        finance,
        medicine,
        technology,
        programming,
        cybersecurity,
        entertainment,
        relationships,
        clothing,
        education,
        business,
        employment,
        transportation,
        travel,
        family,
        worship,
        hygiene,
        sports,
        communication,
        social_media,
        law,
        politics,
        ethics,
        environment,
        daily_life,
    )
    return DomainRegistry(module.DOMAIN for module in modules)
