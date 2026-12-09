"""Business, commerce and marketing."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="business",
    label="Business and commerce",
    description="Trade, partnership, marketing, customers and business income.",
    keywords=("business", "company", "startup", "start-up", "shop", "store", "merchant", "commerce", "commercial", "sell", "selling", "sale", "sales", "buy", "buying", "purchase", "customer", "client", "supplier", "partnership", "shareholder", "revenue", "profit", "marketing", "advertising", "brand", "dropshipping", "franchise", "contract", "invoice", "refund", "warranty", "monopoly", "price fixing", "bribery", "kickback"),
    topics=(
        TopicSeed("trade", "Trade and sales", ("trade", "sell", "selling", "sale", "buy", "buying", "purchase", "merchant")),
        TopicSeed("partnership", "Partnerships and companies", ("partnership", "company", "shareholder", "equity", "profit sharing", "mudarabah", "musharakah")),
        TopicSeed("marketing", "Marketing and advertising", ("marketing", "advertising", "ads", "branding", "influencer marketing", "promotion")),
        TopicSeed("income", "Income and earnings", ("income", "revenue", "profit", "earning", "salary", "commission")),
        TopicSeed("ethics", "Commercial ethics", ("bribery", "kickback", "price fixing", "monopoly", "fraud", "deception", "cheating", "counterfeit", "fake reviews")),
        TopicSeed("dropshipping", "Dropshipping and e-commerce", ("dropshipping", "ecommerce", "e-commerce", "online shop", "marketplace")),
        TopicSeed("service", "Services and consulting", ("consulting", "service", "freelance", "agency", "contractor")),
        TopicSeed("customer", "Customer relations", ("customer service", "refund", "warranty", "complaint", "return policy")),
    ),
    ambiguity=("income_mix",),
    rules="business.yaml",
)
