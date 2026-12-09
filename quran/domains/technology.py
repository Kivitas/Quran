"""Technology, platforms and artificial intelligence usage."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="technology",
    label="Technology and digital life",
    description="Use and creation of digital tools, platforms, automation and AI systems.",
    keywords=("technology", "tech", "digital", "online", "internet", "platform", "computer", "laptop", "phone", "smartphone", "device", "gadget", "automation", "robot", "robotics", "artificial intelligence", "machine learning", "ai", "generative ai", "chatgpt", "deepfake", "algorithm", "cloud", "hosting", "data", "digital product", "digital content", "virtual assistant", "voice clone", "image generation", "automated decision"),
    topics=(
        TopicSeed("ai_use", "Using AI tools", ("use ai", "using ai", "chatgpt", "claude", "ai tool", "ai assistant", "generative ai", "llm")),
        TopicSeed("ai_development", "Developing AI systems", ("develop ai", "build an ai", "train a model", "machine learning model", "ai system", "neural network", "ai startup")),
        TopicSeed("ai_content", "AI-generated content", ("ai generated", "ai-generated", "generated image", "generated art", "voice clone", "deepfake", "synthetic media", "ai music")),
        TopicSeed("automation", "Automation", ("automation", "automate", "automated", "workflow", "rpa", "bot")),
        TopicSeed("privacy", "Privacy and data", ("privacy", "personal data", "data protection", "surveillance", "tracking", "data collection")),
        TopicSeed("platforms", "Online platforms", ("platform", "social media", "marketplace", "app store", "cloud service", "hosting")),
        TopicSeed("copyright", "Digital copyright", ("copyright", "intellectual property", "piracy", "licensing", "plagiarism")),
        TopicSeed("trading_bots", "Automated trading", ("trading bot", "algorithmic trading", "automated trading", "crypto bot")),
    ),
    ambiguity=("software_purpose", "content_context"),
    rules="technology.yaml",
)
