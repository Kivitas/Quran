"""Environmental ethics and stewardship."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="environment",
    label="Environment",
    description="Waste, pollution, animals and stewardship of the earth.",
    keywords=("environment", "environmental", "climate", "pollution", "polluting", "waste", "recycling", "recycle", "sustainability", "sustainable", "conservation", "deforestation", "single-use plastic", "emissions", "carbon", "water waste", "animal welfare", "cruelty to animals", "hunting", "fishing", "pets", "stray animals", "wildlife", "gardening", "composting", "littering", "river", "lake", "pond", "nature", "outdoors", "park"),
    topics=(
        TopicSeed("waste", "Waste and recycling", ("waste", "recycling", "recycle", "littering", "single-use plastic")),
        TopicSeed("pollution", "Pollution", ("pollution", "polluting", "emissions", "carbon", "contamination")),
        TopicSeed("animals", "Animal welfare", ("animal welfare", "cruelty to animals", "pets", "stray", "wildlife", "hunting")),
        TopicSeed("stewardship", "Stewardship", ("stewardship", "conservation", "sustainability", "gardening", "planting")),
    ),
    rules="environment.yaml",
)
