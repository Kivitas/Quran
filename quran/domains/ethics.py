"""General ethics and morality."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="ethics",
    label="Ethics and morality",
    description="Honesty, justice, harm, oppression, charity and environmental duty.",
    keywords=("ethics", "ethical", "morality", "moral", "honesty", "dishonesty", "trust", "trustworthiness", "justice", "injustice", "oppression", "cruelty", "kindness", "mercy", "forgiveness", "charity", "generosity", "greed", "theft", "stealing", "fraud", "corruption", "bribery", "violence", "harm", "exploitation", "manipulation", "deception", "lying", "cheating", "integrity", "accountability"),
    topics=(
        TopicSeed("honesty", "Honesty and truthfulness", ("honesty", "lying", "deception", "truth", "integrity")),
        TopicSeed("justice", "Justice", ("justice", "injustice", "oppression", "fairness", "accountability")),
        TopicSeed("harm", "Harm and violence", ("harm", "violence", "cruelty", "abuse", "exploitation")),
        TopicSeed("wealth", "Wealth and greed", ("theft", "stealing", "fraud", "corruption", "bribery", "greed")),
        TopicSeed("charity", "Charity and generosity", ("charity", "generosity", "donation", "helping the poor")),
        TopicSeed("forgiveness", "Forgiveness and mercy", ("forgiveness", "mercy", "kindness", "reconciliation")),
    ),
    rules="ethics.yaml",
)
