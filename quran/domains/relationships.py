"""Marriage, friendship and gender interaction."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="relationships",
    label="Relationships and social life",
    description="Marriage, engagement, friendship, gender interaction and social conduct.",
    keywords=("marriage", "married", "marry", "divorce", "engagement", "engaged", "dating", "date", "boyfriend", "girlfriend", "friendship", "friend", "friends", "relationship", "crush", "proposal", "nikah", "nikkah", "walima", "mahr", "dowry", "polygamy", "co-wife", "gender interaction", "free mixing", "khalwa", "modesty", "backbiting", "backbite", "gossip", "slander", "rumour", "rumor", "lying", "lying to", "promise", "trust", "privacy", "neighbour", "neighbor", "guest", "hospitality", "respect", "parents", "family ties", "wife", "husband", "spouse", "handshake", "shake hands", "opposite gender", "domestic violence"),
    topics=(
        TopicSeed("marriage", "Marriage", ("marriage", "marry", "nikah", "nikkah", "wedding", "walima", "mahr", "dowry")),
        TopicSeed("divorce", "Divorce", ("divorce", "talaq", "khula", "separation")),
        TopicSeed("engagement", "Engagement and courtship", ("engagement", "engaged", "proposal", "courtship")),
        TopicSeed("dating", "Dating", ("dating", "date", "boyfriend", "girlfriend", "romantic relationship")),
        TopicSeed("friendship", "Friendship", ("friendship", "friend", "friends", "best friend", "companionship")),
        TopicSeed("gender_interaction", "Gender interaction", ("gender interaction", "free mixing", "khalwa", "opposite sex", "male colleague", "female colleague")),
        TopicSeed("backbiting", "Backbiting and gossip", ("backbiting", "gheebah", "gossip", "slander", "rumour", "rumor", "speaking behind")),
        TopicSeed("honesty", "Honesty and promises", ("lying", "lie", "promise", "honesty", "trust", "betrayal", "cheating")),
        TopicSeed("handshake", "Handshakes and physical contact", ("handshake", "shake hands", "shaking hands", "physical contact")),
        TopicSeed("family_ties", "Family ties", ("parents", "mother", "father", "siblings", "family ties", "relatives", "kinship")),
        TopicSeed("neighbours", "Neighbours and guests", ("neighbour", "neighbor", "guest", "hospitality", "hosting")),
    ),
    ambiguity=("income_mix",),
    rules="relationships.yaml",
)
