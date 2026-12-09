"""Curated Quranic references used by bundled rules.

Only references whose chapter:verse is certain are listed.  ``summary`` is a
paraphrase, not a quotation; the engine never renders Arabic text it cannot
verify from a bundled source file.
"""

from __future__ import annotations

from ..types import EvidenceType
from .references import Reference, ReferenceRegistry

#: (id, surah:ayah, paraphrase, verified)
QURAN_VERSES: tuple[tuple[str, str, str, bool], ...] = (
    ("q2_2", "2:2", "This is the Book about which there is no doubt, a guidance for the conscious.", True),
    ("q2_186", "2:186", "When My servants ask you about Me, indeed I am near; I respond to the caller when he calls.", True),
    ("q5_1", "5:1", "Fulfil your contracts; the obligations of contracts are binding upon you.", True),
    ("q4_11", "4:11", "Allah instructs you concerning your children's inheritance: the male receives the share of two females.", True),
    ("q2_43", "2:43", "Establish prayer, give zakat, and bow with those who bow.", True),
    ("q2_110", "2:110", "Establish prayer and give zakat; whatever good you send ahead for yourselves, you will find with Allah.", True),
    ("q2_183", "2:183", "Fasting is prescribed for you as it was prescribed for those before you, so that you may attain God-consciousness.", True),
    ("q3_97", "3:97", "Pilgrimage to the House is a duty owed to Allah by those who are able to undertake the journey.", True),
    ("q5_6", "5:6", "When you rise for prayer, wash your faces and your hands to the elbows and wipe your heads and feet.", True),
    ("q2_168", "2:168", "Eat from what is lawful and good on the earth; do not follow the footsteps of Satan.", True),
    ("q2_173", "2:173", "Carrion, blood, swine flesh and what is dedicated to other than Allah are prohibited; necessity is excepted.", True),
    ("q5_3", "5:3", "Carrion, blood, swine flesh, strangled/beaten/fallen/gored animals and what is dedicated to other than Allah are prohibited; necessity is excepted.", True),
    ("q5_5", "5:5", "The food of the People of the Book is permitted to Muslims, subject to the stated conditions.", True),
    ("q6_118", "6:118", "Eat of that over which the name of Allah has been mentioned, if you believe in His signs.", True),
    ("q6_121", "6:121", "Do not eat of that over which the name of Allah has not been mentioned.", True),
    ("q2_219", "2:219", "Intoxicants and gambling involve sin and some benefit, but their harm outweighs their benefit.", True),
    ("q5_90", "5:90", "Intoxicants, gambling, sacrificial stones and divining arrows are abominations of Satan's work; avoid them.", True),
    ("q5_91", "5:91", "Satan seeks to sow enmity and hatred through intoxicants and gambling and to divert from remembrance and prayer.", True),
    ("q2_275", "2:275", "Allah has permitted trade and prohibited riba.", True),
    ("q2_278", "2:278", "Give up what remains of riba if you are believers.", True),
    ("q2_279", "2:279", "Persisting in riba is described as war from Allah and His Messenger; debt principal may be reclaimed.", True),
    ("q3_130", "3:130", "Do not consume riba doubled and multiplied.", True),
    ("q4_29", "4:29", "Do not consume one another's wealth unjustly; trade by mutual consent is permitted.", True),
    ("q2_188", "2:188", "Do not consume one another's wealth unjustly, nor bribe judges to take property wrongfully.", True),
    ("q4_58", "4:58", "Render trusts to their owners and judge with justice.", True),
    ("q5_2", "5:2", "Cooperate in righteousness and piety, not in sin and aggression.", True),
    ("q5_8", "5:8", "Stand firm for justice as witnesses for Allah, even against yourselves.", True),
    ("q4_135", "4:135", "Stand firm for justice, even against yourselves or your parents and relatives.", True),
    ("q17_32", "17:32", "Do not approach unlawful sexual intercourse; it is an abomination and an evil way.", True),
    ("q17_35", "17:35", "Give full measure and weigh with an even balance.", True),
    ("q7_31", "7:31", "Eat and drink but do not be excessive; Allah does not love the wasteful.", True),
    ("q2_195", "2:195", "Do not throw yourselves into destruction, and do good.", True),
    ("q7_56", "7:56", "Do not cause corruption on the earth after it has been set right.", True),
    ("q49_12", "49:12", "Avoid much suspicion, spying and backbiting; backbiting is likened to eating a brother's flesh.", True),
    ("q49_11", "49:11", "Do not ridicule others, do not insult one another, and do not use offensive nicknames.", True),
    ("q24_19", "24:19", "Those who love to spread indecency among believers will have a painful punishment.", True),
    ("q24_31", "24:31", "Believers are instructed to guard their chastity and modesty.", True),
    ("q33_59", "33:59", "Believers are instructed to draw their outer garments around themselves for modesty and protection.", True),
    (
        "q16_106",
        "16:106",
        "Faith is excepted for one who is compelled while his heart remains firm in belief.",
        True,
    ),
    ("q16_90", "16:90", "Allah commands justice, good conduct and giving to relatives, and forbids indecency, wrongdoing and oppression.", True),
    ("q3_104", "3:104", "Let there be a group among you who call to good, enjoin right and forbid wrong.", True),
    ("q16_125", "16:125", "Invite to the way of your Lord with wisdom and good instruction, and argue in the best manner.", True),
    ("q25_67", "25:67", "The servants of Allah spend neither wastefully nor stingily, but keep a balance in between.", True),
    ("q2_282", "2:282", "When you contract a debt, write it down; writing and witnessing are commanded for justice.", True),
    ("q4_5", "4:5", "Do not give your property to the foolish; provide for them from it.", True),
    ("q5_32", "5:32", "Killing one soul unlawfully is likened to killing all of humanity; saving one is likened to saving all.", True),
    ("q2_42", "2:42", "Do not mix truth with falsehood, nor conceal the truth knowingly.", True),
)


def build_registry() -> ReferenceRegistry:
    registry = ReferenceRegistry()
    for ref_id, citation, summary, verified in QURAN_VERSES:
        registry.add(
            Reference(
                id=ref_id,
                type=EvidenceType.QURAN,
                citation=f"Quran {citation}",
                summary=summary,
                verified=verified,
                note="Paraphrase maintained in quran/sources/quran.py; verify the Arabic text before legal use.",
                uri=f"https://quran.com/{citation}",
            )
        )
    return registry
