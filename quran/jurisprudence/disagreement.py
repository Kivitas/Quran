"""Recognised scholarly disagreement, preserved rather than resolved."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DisagreementRecord:
    topic: str
    question: str
    positions: dict[str, str]
    nature: str = "interpretive"
    note: str = ""

    def position_for(self, school: str) -> str | None:
        return self.positions.get(school)

    @property
    def schools(self) -> tuple[str, ...]:
        return tuple(sorted(self.positions))

    def to_dict(self) -> dict[str, object]:
        return {
            "topic": self.topic,
            "question": self.question,
            "positions": dict(self.positions),
            "nature": self.nature,
            "note": self.note,
        }


RECORDS: tuple[DisagreementRecord, ...] = (
    DisagreementRecord(
        topic="food.gelatin",
        question="Is gelatin from non-pork animals permissible?",
        positions={
            "hanafi": "Many later authorities permit it when effective transformation (istihalah) is established.",
            "maliki": "Positions vary; transformation and source both considered.",
            "shafii": "Depends on whether transformation purifies the substance; scholars differ.",
            "hanbali": "Generally requires a verified halal source; transformation accepted narrowly.",
            "jafari": "Generally requires Islamic slaughter of the source animal.",
        },
        nature="methodological",
        note="Answer depends on the actual source, process and certification, not the word 'gelatin'.",
    ),
    DisagreementRecord(
        topic="hygiene.alcohol_products",
        question="Are external alcohol-based products such as hand sanitiser permissible?",
        positions={
            "hanafi": "External use of alcohol as a solvent is widely permitted; intoxication is the prohibited use.",
            "maliki": "Permitted externally in most contemporary discussions; impurity rulings differ.",
            "shafii": "Some regard the substance as impure; external medical/cleaning use often permitted by necessity.",
            "hanbali": "Tends to restrict alcohol use; external medical use may be allowed by need.",
            "jafari": "Alcohol is treated as impure in many works; external use requires justification.",
        },
        nature="methodological",
        note="Distinguishes intoxicating beverages from technical solvents; usage matters.",
    ),
    DisagreementRecord(
        topic="entertainment.music",
        question="What is the ruling on music and instruments?",
        positions={
            "hanafi": "Instrumental music is generally discouraged or prohibited; limited exceptions discussed.",
            "maliki": "Positions range from prohibition of instruments to permissibility of simple singing.",
            "shafii": "Depends on context and content; instruments discussed at length with disagreement.",
            "hanbali": "Generally restrictive toward instruments; singing with conditions discussed.",
            "jafari": "Distinguishes permissible and impermissible music by content and context.",
        },
        nature="interpretive",
        note="Content, context and purpose materially affect the analysis.",
    ),
    DisagreementRecord(
        topic="finance.bank_employment",
        question="May a Muslim work for a conventional bank?",
        positions={
            "hanafi": "Employment directly writing, witnessing or processing riba is generally prohibited; ancillary roles are debated.",
            "maliki": "Direct involvement in riba contracts is prohibited; support roles assessed by harm and necessity.",
            "shafii": "Direct participation in riba is prohibited; unrelated roles may be permitted with conditions.",
            "hanbali": "Strict position on direct facilitation; ancillary roles require case-by-case assessment.",
            "jafari": "Direct cooperation with riba is prohibited; necessity and role are considered.",
        },
        nature="applied",
        note="The answer depends on the actual duties, not the word 'bank'.",
    ),
    DisagreementRecord(
        topic="finance.crypto",
        question="What is the ruling on cryptocurrency trading?",
        positions={
            "general": "Contemporary scholarly positions differ on volatility (gharar), lack of underlying asset and speculative trading.",
        },
        nature="contemporary",
        note="No settled cross-school consensus; the engine returns DISPUTED and explains the disagreement.",
    ),
    DisagreementRecord(
        topic="food.machine_slaughter",
        question="Is machine slaughter valid?",
        positions={
            "general": "Positions differ on mechanical slaughter, stunning, and the requirement that the slaughterer be Muslim and invoke Allah's name.",
        },
        nature="applied",
        note="Certification and actual process must be established.",
    ),
    DisagreementRecord(
        topic="medicine.vaccines",
        question="Are vaccines containing disputed ingredients permissible?",
        positions={
            "general": "Most contemporary authorities permit vaccination where benefit outweighs harm and no permissible alternative exists.",
        },
        nature="contemporary",
        note="Depends on ingredients and necessity assessment.",
    ),
)


class DisagreementRegistry:
    def __init__(self, records: tuple[DisagreementRecord, ...] = RECORDS) -> None:
        self._records = list(records)

    def add(self, record: DisagreementRecord) -> None:
        self._records.append(record)

    def all(self) -> list[DisagreementRecord]:
        return sorted(self._records, key=lambda r: r.topic)

    def for_topic(self, topic: str) -> DisagreementRecord | None:
        normalised = topic.lower()
        for record in self._records:
            if record.topic.lower() == normalised:
                return record
        for record in self._records:
            if normalised in record.topic.lower() or record.topic.lower() in normalised:
                return record
        return None

    def for_query(self, text: str, topics: list[str] | None = None) -> list[DisagreementRecord]:
        matches: list[DisagreementRecord] = []
        lower = text.lower()
        keywords = {
            "food.gelatin": ("gelatin", "gelatine"),
            "hygiene.alcohol_products": ("sanitiser", "sanitizer", "hand sanitizer", "ethanol", "alcohol-based"),
            "entertainment.music": ("music", "instrument", "song", "singing"),
            "finance.bank_employment": ("bank", "banking"),
            "finance.crypto": ("crypto", "bitcoin", "ethereum", "defi", "staking"),
            "food.machine_slaughter": ("machine slaughter", "stunning", "slaughter"),
            "medicine.vaccines": ("vaccine", "vaccination"),
        }
        for topic, words in keywords.items():
            if topic in (topics or []) or any(word in lower for word in words):
                record = self.for_topic(topic)
                if record:
                    matches.append(record)
        return matches

    def summary(self) -> str:
        return "\n".join(f"- {r.topic}: {r.question} ({r.nature})" for r in self.all())
