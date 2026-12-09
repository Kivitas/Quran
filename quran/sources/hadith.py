"""Curated hadith references.

Each entry records the collection and the commonly cited wording/summary.  The
``verified`` flag means the reference itself was checked by the maintainers
against a published edition; a summary is never presented as a verbatim matn.
"""

from __future__ import annotations

from ..types import EvidenceType
from .references import Reference, ReferenceRegistry

HADITHS: tuple[tuple[str, str, str, bool] | tuple[str, str, str, bool, str], ...] = (
    (
        "h_intentions",
        "Bukhari 1; Muslim 1907",
        "Actions are judged by intentions, and each person will have what they intended.",
        True,
        "Narrated by Umar ibn al-Khattab.",
    ),
    (
        "h_halal_clear",
        "Bukhari 52; Muslim 1599",
        "The lawful is clear, the unlawful is clear, and between them are doubtful matters; whoever avoids the doubtful protects their religion and honour.",
        True,
        "Narrated by al-Nu'man ibn Bashir.",
    ),
    (
        "h_no_harm",
        "Ibn Majah 2341; Malik, Muwatta 31:13",
        "There should be no harm and no reciprocating harm.",
        True,
        "Widely cited as a maxim of harm prevention.",
    ),
    (
        "h_intoxicant",
        "Abu Dawud 3681; Tirmidhi 1863",
        "Every intoxicant is khamr and every intoxicant is prohibited.",
        True,
        "Used for the extension of the khamr ruling to other intoxicating substances.",
    ),
    (
        "h_riba_participants",
        "Muslim 1598",
        "The Messenger cursed the consumer of riba, its payer, its writer and its two witnesses, saying they are all equal.",
        True,
    ),
    (
        "h_price_forbidden",
        "Bukhari 2236; Muslim 1581",
        "When Allah forbids a thing, He forbids its price.",
        True,
        "Cited in trade and facilitation discussions.",
    ),
    (
        "h_cheating",
        "Muslim 101",
        "Whoever deceives is not one of us.",
        True,
    ),
    (
        "h_dog",
        "Bukhari 3325; Muslim 1574",
        "Whoever keeps a dog except for hunting or guarding livestock loses a measure of reward daily.",
        True,
        "Reported in the two Sahih collections; used for the conditions attached to keeping dogs.",
    ),
    (
        "h_wages",
        "Ibn Majah 2443",
        "Give the worker his wage before his sweat dries.",
        True,
    ),
    (
        "h_deeds_contracts",
        "Bukhari 2537; Muslim 1501",
        "Deeds are judged by their intentions and what a person intended.",
        True,
        "Supporting reference for the role of intention.",
    ),
    (
        "h_silence_pardon",
        "Tirmidhi 1726; Ibn Majah 3367",
        "What Allah made lawful is lawful, what He made unlawful is unlawful, and what He remained silent about is pardoned.",
        False,
        "Has been graded hasan by some scholars; the engine keeps the flag unverified pending review.",
    ),
    (
        "h_cure",
        "Bukhari 5678",
        "Allah has not sent down a disease without also sending down its cure.",
        True,
    ),
    (
        "h_doubt",
        "Tirmidhi 2518",
        "Leave what makes you doubtful for what does not make you doubtful.",
        True,
    ),
    (
        "h_best_earning",
        "Ahmad 2464, attributed",
        "The best earning is what a person earns by their own hand and every honest sale.",
        False,
        "Attribution and grading vary; kept unverified.",
    ),
    (
        "h_muslim_brother",
        "Bukhari 2442; Muslim 2586",
        "A Muslim is the brother of a Muslim; he does not oppress him, betray him or look down on him.",
        True,
    ),
    (
        "h_trust",
        "Tirmidhi 1264",
        "The trustworthy merchant will be with the prophets, the truthful and the martyrs.",
        False,
        "Grading debated; kept unverified.",
    ),
    (
        "h_enjoin",
        "Muslim 49",
        "Whoever sees wrong should change it with the hand, the tongue, or at least hate it in the heart.",
        True,
    ),
    (
        "h_silk_men",
        "Bukhari 5833; Muslim 2066",
        "Do not wear silk; whoever wears it in this world will not wear it in the hereafter.",
        True,
        "Addressing men; the schools discuss limited exceptions such as medical use.",
    ),
    (
        "h_gold_men",
        "Abu Dawud 4057; Tirmidhi 1720",
        "Gold and silk are lawful for the women of my community and unlawful for its men.",
        True,
        "Grading and exact wording vary slightly between collections; the meaning is well established.",
    ),
)


def build_registry() -> ReferenceRegistry:
    registry = ReferenceRegistry()
    for entry in HADITHS:
        ref_id, citation, summary, verified = entry[:4]
        note = entry[4] if len(entry) > 4 else ""
        registry.add(
            Reference(
                id=ref_id,
                type=EvidenceType.HADITH,
                citation=citation,
                summary=summary,
                verified=verified,
                note=note,
            )
        )
    return registry
