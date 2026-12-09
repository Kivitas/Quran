"""Sports, exercise and competition."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="sports",
    label="Sports and exercise",
    description="Exercise, competitive sport, spectatorship and betting.",
    keywords=("sport", "sports", "exercise", "gym", "fitness", "workout", "football", "soccer", "basketball", "cricket", "tennis", "boxing", "mma", "wrestling", "running", "marathon", "cycling", "swimming", "athletics", "competition", "tournament", "match", "stadium", "olympics", "esports", "betting on sports", "gym membership"),
    topics=(
        TopicSeed("exercise", "Exercise", ("exercise", "gym", "fitness", "workout", "running", "swimming", "cycling")),
        TopicSeed("competition", "Competitive sport", ("football", "soccer", "basketball", "cricket", "tennis", "boxing", "mma", "tournament", "competition", "match")),
        TopicSeed("spectating", "Watching sport", ("watch football", "watch soccer", "watch sports", "stadium", "ticket")),
        TopicSeed("betting", "Sports betting", ("betting", "sports betting", "bet on", "odds", "bookmaker")),
        TopicSeed("esports", "Esports", ("esports", "e-sports", "competitive gaming")),
    ),
    rules="sports.yaml",
)
