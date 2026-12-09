"""Politics, governance and civic participation."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="politics",
    label="Politics and governance",
    description="Voting, public office, activism and governance ethics.",
    keywords=("politics", "political", "government", "governance", "election", "elections", "vote", "voting", "candidate", "parliament", "senate", "congress", "minister", "president", "policy", "campaign", "activism", "protest", "lobbying", "public office", "civil service", "citizenship", "nationalism", "war", "military", "peace treaty", "sanctions", "foreign policy"),
    topics=(
        TopicSeed("voting", "Voting and elections", ("vote", "voting", "election", "ballot", "candidate")),
        TopicSeed("public_office", "Public office", ("public office", "minister", "parliament", "congress", "senate", "civil service")),
        TopicSeed("activism", "Activism and protest", ("activism", "protest", "demonstration", "campaign", "petition")),
        TopicSeed("war", "War and conflict", ("war", "military", "armed conflict", "sanctions", "peace treaty")),
        TopicSeed("governance", "Governance ethics", ("corruption", "bribery", "nepotism", "public funds", "accountability")),
    ),
    rules="politics.yaml",
)
