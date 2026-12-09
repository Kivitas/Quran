"""Knowledge-graph entity model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Entity:
    id: str
    label: str
    type: str = "concept"
    aliases: tuple[str, ...] = ()
    attributes: dict[str, Any] = field(default_factory=dict)
    description: str = ""
    domains: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.id or not self.id.strip():
            raise ValueError("Entity id must not be empty")
        self.id = self.id.strip().lower().replace(" ", "_")
        self.aliases = tuple(dict.fromkeys(a.strip().lower() for a in self.aliases if a.strip()))

    def alias_list(self) -> list[str]:
        return [self.id, self.label.lower(), *self.aliases]

    def attribute(self, name: str, default: Any = None) -> Any:
        return self.attributes.get(name, default)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "type": self.type,
            "aliases": list(self.aliases),
            "attributes": dict(self.attributes),
            "description": self.description,
            "domains": list(self.domains),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Entity:
        return cls(
            id=str(data["id"]),
            label=str(data.get("label", data["id"])),
            type=str(data.get("type", "concept")),
            aliases=tuple(data.get("aliases", ())),
            attributes=dict(data.get("attributes", {})),
            description=str(data.get("description", "")),
            domains=tuple(data.get("domains", ())),
        )
