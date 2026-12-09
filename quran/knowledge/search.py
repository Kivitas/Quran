"""Deterministic knowledge-base search (no embeddings)."""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass

from .entities import Entity
from .graph import KnowledgeGraph


@dataclass
class SearchHit:
    entity: Entity
    score: float
    matched_on: str

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.entity.id,
            "label": self.entity.label,
            "score": round(self.score, 3),
            "matched_on": self.matched_on,
            "type": self.entity.type,
        }

    def __str__(self) -> str:
        return f"{self.entity.label} ({self.entity.id}) score={self.score:.2f} via {self.matched_on}"


class SearchEngine:
    """Exact, token-overlap and fuzzy search over graph entities."""

    def __init__(self, graph: KnowledgeGraph) -> None:
        self.graph = graph

    def search(self, query: str, limit: int = 10, threshold: float = 0.45) -> list[SearchHit]:
        query = query.strip().lower()
        if not query:
            return []
        query_tokens = set(re.findall(r"[a-z0-9]+", query))
        hits: list[SearchHit] = []

        for entity in self.graph.nodes():
            best = 0.0
            matched = ""
            candidates = [(entity.id, 1.0, "id"), (entity.label.lower(), 0.98, "label")]
            candidates.extend((alias, 0.96, "alias") for alias in entity.aliases)

            for candidate, base, kind in candidates:
                if candidate == query:
                    score, where = base, kind
                elif query in candidate and len(query) >= 3:
                    score, where = base * 0.8, f"{kind}_substring"
                else:
                    overlap = len(query_tokens & set(re.findall(r"[a-z0-9]+", candidate)))
                    token_score = overlap / max(len(query_tokens), 1)
                    fuzzy = difflib.SequenceMatcher(None, query, candidate).ratio()
                    score = max(token_score * 0.85, fuzzy * 0.6)
                    where = f"{kind}_fuzzy" if score >= fuzzy * 0.6 else f"{kind}_token"
                if score > best:
                    best, matched = score, where
            if best >= threshold:
                hits.append(SearchHit(entity, round(best, 4), matched))

        hits.sort(key=lambda h: (-h.score, h.entity.id))
        return hits[:limit]

    def find_by_domain(self, domain: str) -> list[Entity]:
        return self.graph.entities_for_domain(domain)
