"""Typed relationships between knowledge-graph entities."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RelationType(str, Enum):
    IS_A = "IS_A"
    PART_OF = "PART_OF"
    CONTAINS = "CONTAINS"
    DERIVED_FROM = "DERIVED_FROM"
    USED_FOR = "USED_FOR"
    CAUSES = "CAUSES"
    REQUIRES = "REQUIRES"
    CONTRADICTS = "CONTRADICTS"
    EXEMPTS = "EXEMPTS"
    DEPENDS_ON = "DEPENDS_ON"
    RELATED_TO = "RELATED_TO"
    FACILITATES = "FACILITATES"
    PROHIBITS = "PROHIBITS"
    PERMITS = "PERMITS"
    DISPUTES = "DISPUTES"

    @classmethod
    def parse(cls, value: str | RelationType) -> RelationType:
        if isinstance(value, RelationType):
            return value
        raw = str(value).strip().upper().replace("-", "_").replace(" ", "_")
        return cls(raw)


#: Relations whose direction carries semantic inheritance.
INHERITANCE_RELATIONS = frozenset({RelationType.IS_A, RelationType.PART_OF})
#: Relations considered symmetric for reachability purposes.
SYMMETRIC_RELATIONS = frozenset({RelationType.RELATED_TO, RelationType.CONTRADICTS, RelationType.DISPUTES})
INVERSE_RELATIONS = {
    RelationType.IS_A: "HAS_SUBTYPE",
    RelationType.PART_OF: "HAS_PART",
    RelationType.CONTAINS: "CONTAINED_IN",
    RelationType.DERIVED_FROM: "SOURCE_OF",
    RelationType.USED_FOR: "USES",
    RelationType.CAUSES: "CAUSED_BY",
    RelationType.REQUIRES: "REQUIRED_BY",
    RelationType.EXEMPTS: "EXEMPTED_BY",
    RelationType.DEPENDS_ON: "DEPENDED_ON_BY",
    RelationType.FACILITATES: "FACILITATED_BY",
}


@dataclass(frozen=True)
class Edge:
    source: str
    relation: RelationType
    target: str
    weight: float = 1.0
    note: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "relation", RelationType.parse(self.relation))
        if self.weight <= 0:
            raise ValueError("Edge weight must be positive")

    def to_dict(self) -> dict[str, object]:
        return {
            "source": self.source,
            "relation": self.relation.value,
            "target": self.target,
            "weight": self.weight,
            "note": self.note,
        }

    def describe(self) -> str:
        return f"{self.source} --{self.relation.value}--> {self.target}"


#: Default weights used when a relation has no explicit weight.
RELATION_WEIGHTS: dict[RelationType, float] = {
    RelationType.IS_A: 1.0,
    RelationType.PART_OF: 1.1,
    RelationType.CONTAINS: 1.2,
    RelationType.DERIVED_FROM: 1.3,
    RelationType.PROHIBITS: 1.0,
    RelationType.PERMITS: 1.0,
    RelationType.EXEMPTS: 1.2,
    RelationType.REQUIRES: 1.1,
    RelationType.RELATED_TO: 2.0,
}
