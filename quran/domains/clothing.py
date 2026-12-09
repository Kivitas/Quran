"""Clothing, adornment and personal appearance."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="clothing",
    label="Clothing and appearance",
    description="Modesty, materials, jewellery, cosmetics and grooming.",
    keywords=("clothing", "clothes", "dress", "dressing", "hijab", "niqab", "abaya", "modesty", "awrah", "silk", "gold", "jewellery", "jewelry", "ring", "necklace", "tattoo", "piercing", "makeup", "cosmetics", "perfume", "fragrance", "grooming", "beard", "hair", "hairstyle", "nails", "nail polish", "clothing material", "leather", "fur", "wig", "hair dye"),
    topics=(
        TopicSeed("modesty", "Modesty and hijab", ("hijab", "niqab", "abaya", "modesty", "awrah", "cover")),
        TopicSeed("materials", "Clothing materials", ("silk", "leather", "fur", "wool", "cashmere", "synthetic")),
        TopicSeed("jewellery", "Jewellery", ("gold", "jewellery", "jewelry", "silver", "ring", "necklace", "bracelet")),
        TopicSeed("cosmetics", "Cosmetics", ("makeup", "cosmetics", "lipstick", "foundation", "cosmetic ingredients")),
        TopicSeed("grooming", "Grooming", ("beard", "hair", "hairstyle", "nail", "tattoo", "piercing", "wig", "hair dye")),
        TopicSeed("perfume", "Perfume", ("perfume", "fragrance", "cologne", "attar", "alcohol-based perfume")),
        TopicSeed("gold_silk", "Gold and silk for men", ("gold for men", "silk for men", "gold ring", "silk tie")),
    ),
    rules="clothing.yaml",
)
