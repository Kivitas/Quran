"""Domain definitions: taxonomy seeds, keywords and ambiguity hooks."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TopicSeed:
    id: str
    label: str
    keywords: tuple[str, ...] = ()
    aliases: tuple[str, ...] = ()
    parent: str | None = None

    @property
    def all_terms(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys((*self.keywords, *self.aliases, self.id, self.label.lower())))


@dataclass(frozen=True)
class Domain:
    id: str
    label: str
    description: str
    keywords: tuple[str, ...]
    topics: tuple[TopicSeed, ...] = ()
    parent: str | None = None
    ambiguity: tuple[str, ...] = ()
    rules: str = ""
    notes: str = ""
    aliases: tuple[str, ...] = ()

    def topic_terms(self) -> dict[str, tuple[str, ...]]:
        return {topic.id: topic.all_terms for topic in self.topics}

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "label": self.label,
            "description": self.description,
            "keywords": list(self.keywords),
            "topics": [
                {"id": t.id, "label": t.label, "keywords": list(t.keywords), "parent": t.parent}
                for t in self.topics
            ],
            "ambiguity": list(self.ambiguity),
            "rules": self.rules,
        }


@dataclass
class DomainMatch:
    domain: str
    topic: str | None
    score: float
    runner_up: str | None = None
    margin: float = 0.0
    matched_terms: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "domain": self.domain,
            "topic": self.topic,
            "score": round(self.score, 3),
            "runner_up": self.runner_up,
            "margin": round(self.margin, 3),
            "matched_terms": list(self.matched_terms),
        }
