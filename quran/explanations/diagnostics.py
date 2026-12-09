"""Engine diagnostics: coverage, validation and capability reporting."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..constants import ENGINE_NAME, MADHHABS, __version__
from ..logic.truth_tables import format_table
from ..pork.evaluator import available_predicates


@dataclass
class Diagnostics:
    engine: Any

    def rules(self) -> dict[str, Any]:
        return self.engine.rules.stats()

    def knowledge(self) -> dict[str, Any]:
        return self.engine.knowledge.stats()

    def domains(self) -> dict[str, Any]:
        registry = self.engine.domains
        return {
            "count": len(registry.all()),
            "topics": sum(len(domain.topics) for domain in registry.all()),
            "rule_files": registry.rules_files(),
        }

    def capabilities(self) -> dict[str, Any]:
        from ..language.multilingual import capabilities

        return {
            "languages": capabilities(),
            "predicates": available_predicates(),
            "madhhab": list(MADHHABS),
            "pipeline_stages": self.engine.pipeline.stage_names(),
            "deterministic": True,
            "ai_or_ml": False,
        }

    def cache(self) -> dict[str, int]:
        return self.engine.cache.stats()

    def validation(self) -> str:
        report = self.engine.knowledge.validate()
        rule_report = self.engine.rules.validate()
        return report.to_text() + "\n" + rule_report.to_text()

    def truth_tables(self) -> dict[str, str]:
        return {name: format_table(name) for name in ("NOT", "AND", "OR", "IMPLIES", "XOR")}

    def report(self) -> str:
        rules = self.rules()
        knowledge = self.knowledge()
        domains = self.domains()
        caps = self.capabilities()
        lines = [
            f"{ENGINE_NAME} v{__version__} — diagnostics",
            "-" * 60,
            f"Entities: {knowledge.get('entities')}  Edges: {knowledge.get('edges')}  Aliases: {knowledge.get('aliases')}",
            f"Domains: {domains['count']}  Topics: {domains['topics']}",
            f"Rules: {rules['rules']}  Verified: {rules['verified_rules']}  User: {rules['user_rules']}",
            f"Evidence items: {rules['evidence_items']}  Verified: {rules['verified_evidence']}",
            f"Cache: {self.cache()}",
            f"Pipeline stages: {len(caps['pipeline_stages'])}",
            f"Predicates: {len(caps['predicates'])}",
            f"Deterministic: {caps['deterministic']}  AI/ML: {caps['ai_or_ml']}",
            "",
            "Languages:",
        ]
        for language, support in caps["languages"].items():
            lines.append(f"  {language}: {support}")
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "rules": self.rules(),
            "knowledge": self.knowledge(),
            "domains": self.domains(),
            "capabilities": self.capabilities(),
            "cache": self.cache(),
        }
