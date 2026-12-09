"""Communication, speech and correspondence."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="communication",
    label="Communication",
    description="Speech, messaging, privacy of conversation and truthfulness.",
    keywords=("communication", "speech", "speak", "talking", "talk", "message", "messaging", "texting", "email", "letter", "conversation", "phone call", "call", "voicemail", "language", "swearing", "cursing", "insult", "mockery", "ridicule", "nickname", "rumour", "rumor", "secrets", "confidentiality", "eavesdropping", "recording", "screenshot"),
    topics=(
        TopicSeed("speech", "Speech and conversation", ("speech", "speak", "talking", "conversation", "call")),
        TopicSeed("messaging", "Messaging and email", ("message", "messaging", "texting", "email", "whatsapp", "dm")),
        TopicSeed("manner", "Manners of speech", ("swearing", "cursing", "insult", "mockery", "ridicule", "nickname", "gossip", "rumour")),
        TopicSeed("privacy", "Privacy of communication", ("confidentiality", "eavesdropping", "recording", "screenshot", "secret")),
        TopicSeed("honesty", "Truthfulness", ("lying", "truth", "honesty", "deception")),
    ),
    rules="communication.yaml",
)
