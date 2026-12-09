"""Everyday activities that do not belong to a specialised domain."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="daily_life",
    label="Daily life",
    description="Eating, sleeping, shopping, cleaning, hobbies and routine activities.",
    keywords=("daily life", "everyday", "routine", "sleep", "sleeping", "nap", "eat", "eating", "drink", "drinking", "shopping", "shop", "buy groceries", "cleaning", "cook", "cooking", "gardening", "hobby", "hobbies", "reading", "walking", "travel", "exercise", "rest", "relax", "movie night", "game night", "gift", "gifts", "celebration", "birthday", "anniversary", "new year", "christmas", "halloween", "valentine", "house", "rent", "renting", "mortgage", "neighbour", "pet", "pets", "dog", "cat", "laundry", "dishes", "homework", "commute", "smoking", "cigarette", "vape", "tobacco"),
    topics=(
        TopicSeed("eating", "Eating and drinking", ("eat", "eating", "drink", "drinking", "meal", "snack")),
        TopicSeed("sleep", "Sleep and rest", ("sleep", "sleeping", "nap", "rest", "relax")),
        TopicSeed("shopping", "Shopping", ("shopping", "shop", "buy groceries", "purchase")),
        TopicSeed("home", "Home and housing", ("house", "rent", "renting", "mortgage", "home ownership", "landlord")),
        TopicSeed("hobbies", "Hobbies", ("hobby", "hobbies", "reading", "gardening", "walking", "fishing", "collecting")),
        TopicSeed("celebrations", "Celebrations and gifts", ("birthday", "anniversary", "new year", "christmas", "halloween", "valentine", "celebration", "gift")),
        TopicSeed("pets", "Pets and animals", ("pet", "pets", "dog", "cat", "animal")),
        TopicSeed("smoking", "Smoking and tobacco", ("smoking", "smoke", "cigarette", "vape", "vaping", "tobacco", "shisha")),
        TopicSeed("chores", "Household chores", ("laundry", "dishes", "cleaning", "chores")),
    ),
    rules="daily_life.yaml",
)
