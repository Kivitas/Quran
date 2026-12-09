"""Food, ingredients and slaughtering."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="food",
    label="Food and drink",
    description="Permissibility of foods, ingredients, additives, slaughter and certification.",
    keywords=("food", "eat", "eating", "drink", "meat", "ingredient", "ingredients", "recipe", "restaurant", "gelatin", "gelatine", "lard", "additive", "e-number", "halal", "slaughter", "cook", "cooking", "meal", "snack", "beverage"),
    topics=(
        TopicSeed("pork", "Pork and swine derivatives", ("pork", "pig", "bacon", "ham", "lard", "swine", "porcine")),
        TopicSeed("meat", "Meat and poultry", ("meat", "chicken", "beef", "lamb", "goat", "poultry", "veal", "mutton")),
        TopicSeed("seafood", "Seafood", ("seafood", "fish", "shrimp", "prawn", "crab", "lobster", "shellfish", "salmon", "tuna")),
        TopicSeed("gelatin", "Gelatin and collagen", ("gelatin", "gelatine", "collagen", "isinglass", "animal by-product")),
        TopicSeed("additives", "Additives and E-numbers", ("additive", "e-number", "e number", "emulsifier", "preservative", "colourant", "flavouring", "mono- and diglycerides", "monoglycerides")),
        TopicSeed("intoxicants", "Intoxicants in food and drink", ("alcohol", "ethanol", "wine", "beer", "spirits", "khamr", "intoxicant", "fermented", "vanilla extract")),
        TopicSeed("slaughter", "Slaughter and stunning", ("slaughter", "slaughtered", "stunning", "stunned", "zabiha", "zabihah", "mechanical slaughter", "hand slaughter")),
        TopicSeed("certification", "Halal certification", ("certified", "certification", "halal certificate", "halal logo", "unverified supplier")),
        TopicSeed("cross_contamination", "Cross-contamination", ("cross-contamination", "cross contamination", "shared fryer", "shared kitchen", "contaminated")),
        TopicSeed("supplements", "Supplements and medicines as food", ("supplement", "vitamin", "protein powder", "capsule", "softgel")),
        TopicSeed("fermentation", "Fermentation", ("fermentation", "fermented", "vinegar", "yeast", "kombucha")),
    ),
    ambiguity=("slaughter_method", "undisclosed_ingredients", "alcohol_use"),
    rules="food.yaml",
)
