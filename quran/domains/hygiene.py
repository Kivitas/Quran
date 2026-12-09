"""Hygiene, cleaning and personal care products."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="hygiene",
    label="Hygiene and personal care",
    description="Cleaning, sanitation, toiletries and alcohol-based products.",
    keywords=("hygiene", "clean", "cleaning", "sanitiser", "sanitizer", "hand sanitizer", "hand sanitiser", "soap", "shampoo", "toothpaste", "mouthwash", "deodorant", "toiletries", "bathroom", "toilet", "shower", "wudu", "impurity", "najis", "alcohol-based", "ethanol", "disinfectant", "detergent", "laundry", "skincare", "lotion", "sunscreen", "wet wipes"),
    topics=(
        TopicSeed("alcohol_products", "Alcohol-based hygiene products", ("hand sanitizer", "hand sanitiser", "alcohol-based", "ethanol", "sanitiser", "sanitizer", "disinfectant")),
        TopicSeed("cleaning", "Cleaning", ("clean", "cleaning", "detergent", "laundry", "disinfect")),
        TopicSeed("toiletries", "Toiletries", ("soap", "shampoo", "toothpaste", "mouthwash", "deodorant")),
        TopicSeed("skincare", "Skincare and cosmetics", ("skincare", "lotion", "sunscreen", "moisturiser", "moisturizer")),
        TopicSeed("purity", "Ritual purity", ("najis", "impurity", "ritual purity", "taharah")),
    ),
    ambiguity=("alcohol_use",),
    rules="hygiene.yaml",
)
