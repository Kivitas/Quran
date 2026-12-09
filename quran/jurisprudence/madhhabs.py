"""Jurisprudential school profiles and selection."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..constants import MADHHAB_ALIASES, MADHHABS
from ..exceptions import MadhhabNotFoundError


@dataclass(frozen=True)
class MadhhabProfile:
    id: str
    name: str
    founder: str
    principles: tuple[str, ...]
    notes: str
    major_works: tuple[str, ...] = ()
    cautions: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "name": self.name,
            "founder": self.founder,
            "principles": list(self.principles),
            "notes": self.notes,
            "major_works": list(self.major_works),
        }


PROFILES: dict[str, MadhhabProfile] = {
    "hanafi": MadhhabProfile(
        id="hanafi",
        name="Hanafi",
        founder="Abu Hanifa al-Nu'man ibn Thabit (d. 150 AH)",
        principles=("Quran", "Sunnah", "Ijma", "Qiyas", "Istihsan", "Urf"),
        notes=(
            "Prominent use of qiyas and istihsan; broad reliance on custom in commercial and "
            "daily-life matters. Transmitted through Abu Yusuf and al-Shaybani."
        ),
        major_works=("Kitab al-Kharaj", "al-Mabsut", "Bada'i al-Sana'i"),
        cautions=("Later Hanafi fatwa collections sometimes differ from the school's earliest positions.",),
    ),
    "maliki": MadhhabProfile(
        id="maliki",
        name="Maliki",
        founder="Malik ibn Anas (d. 179 AH)",
        principles=("Quran", "Sunnah", "Practice of Madinah", "Ijma", "Maslahah mursalah", "Sadd al-dhara'i"),
        notes=(
            "Gives weight to the inherited practice of Madinah and to public interest; cautious "
            "about unrestricted analogy."
        ),
        major_works=("al-Muwatta", "al-Mudawwana", "Bidayat al-Mujtahid (comparative)"),
        cautions=("Reports of early Maliki positions are often transmitted in multiple variants.",),
    ),
    "shafii": MadhhabProfile(
        id="shafii",
        name="Shafi'i",
        founder="Muhammad ibn Idris al-Shafi'i (d. 204 AH)",
        principles=("Quran", "Sunnah", "Ijma", "Qiyas", "Istishab"),
        notes=(
            "Systematised usul al-fiqh; distinguishes the old (qadim) and new (jadid) positions. "
            "Strong emphasis on explicit textual evidence."
        ),
        major_works=("al-Risala", "al-Umm", "al-Majmu' (later commentary)"),
        cautions=("The school's legal literature is layered; attributions require care.",),
    ),
    "hanbali": MadhhabProfile(
        id="hanbali",
        name="Hanbali",
        founder="Ahmad ibn Hanbal (d. 241 AH)",
        principles=("Quran", "Sunnah", "Athar of the Companions", "Weak hadith in some cases", "Qiyas when necessary"),
        notes=(
            "Prioritises transmitted reports and avoids speculative analogy; the school's applied "
            "positions were elaborated by later authorities."
        ),
        major_works=("al-Musnad", "al-Mughni", "Majmu' al-Fatawa (Ibn Taymiyya)"),
        cautions=("Attributions to Ahmad himself are not always the school's settled position.",),
    ),
    "jafari": MadhhabProfile(
        id="jafari",
        name="Ja'fari",
        founder="Ja'far al-Sadiq (d. 148 AH), systematised in later Usuli works",
        principles=("Quran", "Sunnah via the Ahl al-Bayt", "Ijma", "Aql (reason)", "Usul al-fiqh"),
        notes=(
            "The Ja'fari school has its own hadith corpus and usul tradition. This library includes "
            "only a small, explicitly sourced subset and does not claim comprehensive coverage."
        ),
        major_works=("al-Kafi (hadith)", "Jawahir al-Kalam", "al-Urwa al-Wuthqa"),
        cautions=(
            "Coverage in this engine is deliberately limited; results for the Ja'fari school must "
            "not be presented as representative without verification.",
        ),
    ),
}


class MadhhabRegistry:
    def __init__(self) -> None:
        self._profiles = dict(PROFILES)

    def resolve(self, name: str | None) -> str:
        if name is None:
            return "general"
        key = name.strip().lower()
        resolved = MADHHAB_ALIASES.get(key, key)
        if resolved == "general":
            return "general"
        if resolved not in self._profiles:
            raise MadhhabNotFoundError(name, tuple(self._profiles))
        return resolved

    def get(self, name: str) -> MadhhabProfile:
        resolved = self.resolve(name)
        if resolved == "general":
            return MadhhabProfile(
                id="general",
                name="General / cross-school",
                founder="",
                principles=("Quran", "Sunnah", "Consensus where established", "Recognised analogy"),
                notes="Applies rules marked for all schools and reports disagreement rather than choosing for the user.",
            )
        return self._profiles[resolved]

    def all(self) -> list[MadhhabProfile]:
        return [self._profiles[k] for k in MADHHABS]

    def ids(self) -> tuple[str, ...]:
        return MADHHABS

    def describe_all(self) -> str:
        lines = []
        for profile in self.all():
            lines.append(f"{profile.name} ({profile.id}) — founded: {profile.founder}")
            lines.append(f"  Principles: {', '.join(profile.principles)}")
            lines.append(f"  {profile.notes}")
        return "\n".join(lines)


def comparison_scope() -> tuple[str, ...]:
    return MADHHABS
