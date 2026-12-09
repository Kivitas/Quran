"""Family structure: children, inheritance, adoption and guardianship."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="family",
    label="Family",
    description="Children, inheritance, adoption, guardianship and family obligations.",
    keywords=("family", "children", "child", "son", "daughter", "parenting", "custody", "inheritance", "inheritance law", "will", "wasiyyah", "adoption", "adopt", "guardianship", "wali", "orphan", "foster", "breastfeeding", "upbringing", "discipline", "elderly parents", "sibling", "in-laws", "wife", "husband", "spouse", "domestic violence"),
    topics=(
        TopicSeed("children", "Children and upbringing", ("children", "child", "parenting", "upbringing", "discipline", "son", "daughter")),
        TopicSeed("inheritance", "Inheritance", ("inheritance", "inheritance law", "will", "wasiyyah", "estate", "heir")),
        TopicSeed("adoption", "Adoption and fostering", ("adoption", "adopt", "foster", "orphan", "guardianship")),
        TopicSeed("custody", "Custody", ("custody", "guardian", "guardianship", "wali")),
        TopicSeed("parents", "Parents and elders", ("parents", "elderly parents", "mother", "father", "filial")),
    ),
    rules="family.yaml",
)
