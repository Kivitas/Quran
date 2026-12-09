"""Hierarchical topic taxonomy independent of the PORK core."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Topic:
    id: str
    label: str
    parent: str | None = None
    aliases: tuple[str, ...] = ()
    domains: tuple[str, ...] = ()
    children: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "label": self.label,
            "parent": self.parent,
            "aliases": list(self.aliases),
            "children": list(self.children),
        }


class Taxonomy:
    """A tree of domains and subtopics, extensible at runtime."""

    def __init__(self) -> None:
        self._topics: dict[str, Topic] = {}
        self._alias: dict[str, str] = {}

    def add(self, topic: Topic) -> None:
        node_id = topic.id.strip().lower()
        topic.id = node_id
        self._topics[node_id] = topic
        self._alias[node_id] = node_id
        self._alias[topic.label.lower()] = node_id
        for alias in topic.aliases:
            self._alias[alias.lower()] = node_id
        if topic.parent:
            self._topics.setdefault(topic.parent, Topic(topic.parent, topic.parent.title()))
            self._topics[topic.parent].children.append(node_id)

    def get(self, topic_id: str) -> Topic | None:
        key = self._alias.get(topic_id.strip().lower(), topic_id.strip().lower())
        return self._topics.get(key)

    def get_topic(self, topic_id: str) -> dict[str, object]:
        topic = self.get(topic_id)
        if topic is None:
            return {}
        return {**topic.to_dict(), "subtopics": self.get_subtopics(topic.id)}

    def get_subtopics(self, topic_id: str) -> list[str]:
        topic = self.get(topic_id)
        if topic is None:
            return []
        return sorted(topic.children)

    def children(self, topic_id: str) -> list[Topic]:
        topic = self.get(topic_id)
        if topic is None:
            return []
        return [self._topics[c] for c in topic.children if c in self._topics]

    def ancestors(self, topic_id: str) -> list[str]:
        chain: list[str] = []
        topic = self.get(topic_id)
        while topic and topic.parent:
            chain.append(topic.parent)
            topic = self._topics.get(topic.parent)
        return chain

    def path(self, topic_id: str) -> list[str]:
        return list(reversed(self.ancestors(topic_id))) + [topic_id]

    def walk(self) -> list[Topic]:
        return [self._topics[k] for k in sorted(self._topics)]

    def roots(self) -> list[Topic]:
        return [t for t in self.walk() if not t.parent]

    def resolve_phrase(self, text: str) -> list[str]:
        lowered = text.lower()
        matches = {
            node_id for alias, node_id in self._alias.items() if alias and alias in lowered
        }
        return sorted(matches)

    def __contains__(self, topic_id: object) -> bool:
        return topic_id in self._alias

    def __len__(self) -> int:
        return len(self._topics)
