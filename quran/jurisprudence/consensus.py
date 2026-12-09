"""Broad consensus statements with explicit, cautious provenance."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConsensusRecord:
    topic: str
    statement: str
    level: str
    note: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "topic": self.topic,
            "statement": self.statement,
            "level": self.level,
            "note": self.note,
        }


#: Only statements that are genuinely uncontested across the mainstream schools
#: are recorded here.  ``level`` is deliberately conservative.
RECORDS: tuple[ConsensusRecord, ...] = (
    ConsensusRecord(
        "food.pork",
        "The flesh of swine is prohibited by explicit Quranic text.",
        "explicit_text_and_consensus",
        "Quran 2:173 and 5:3; no mainstream school disputes the prohibition.",
    ),
    ConsensusRecord(
        "food.intoxicants",
        "Intoxicating beverages (khamr) are prohibited.",
        "explicit_text_and_consensus",
        "Quran 5:90-91; disagreement concerns what counts as an intoxicant, not the core prohibition.",
    ),
    ConsensusRecord(
        "finance.riba",
        "Riba (interest/usury) is prohibited.",
        "explicit_text_and_consensus",
        "Quran 2:275-279; disagreement concerns classification of modern instruments, not the prohibition itself.",
    ),
    ConsensusRecord(
        "finance.gambling",
        "Gambling (maysir) is prohibited.",
        "explicit_text_and_consensus",
        "Quran 5:90; disagreement concerns what constitutes gambling in edge cases.",
    ),
    ConsensusRecord(
        "ethics.theft",
        "Taking another person's property without right is prohibited.",
        "explicit_text_and_consensus",
        "Quran 2:188 and 4:29.",
    ),
    ConsensusRecord(
        "ethics.lying",
        "Lying is prohibited; exceptions discussed are narrow and require justification.",
        "broad_agreement",
        "The prohibition is established; the scope of exceptions is debated.",
    ),
    ConsensusRecord(
        "ethics.harm",
        "Causing harm to others is prohibited without justified cause.",
        "broad_agreement",
        "Hadith 'no harm, no reciprocating harm'; applies across domains.",
    ),
    ConsensusRecord(
        "ethics.oppression",
        "Oppression and injustice are prohibited.",
        "explicit_text_and_consensus",
        "Quran 16:90; 4:135.",
    ),
    ConsensusRecord(
        "family.marriage",
        "Marriage is permitted and encouraged; its detailed conditions are elaborated by the schools.",
        "broad_agreement",
    ),
)


class ConsensusRegistry:
    def __init__(self, records: tuple[ConsensusRecord, ...] = RECORDS) -> None:
        self._records = list(records)

    def all(self) -> list[ConsensusRecord]:
        return sorted(self._records, key=lambda r: r.topic)

    def for_topic(self, topic: str) -> ConsensusRecord | None:
        normalised = topic.lower()
        for record in self._records:
            if record.topic.lower() == normalised:
                return record
        return None

    def count(self) -> int:
        return len(self._records)

    def strong(self) -> list[ConsensusRecord]:
        return [r for r in self._records if r.level == "explicit_text_and_consensus"]
