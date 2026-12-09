"""Social media, content and online conduct."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="social_media",
    label="Social media",
    description="Platforms, posting, influencer work and online conduct.",
    keywords=("social media", "instagram", "facebook", "tiktok", "twitter", "x.com", "youtube", "snapchat", "linkedin", "reddit", "threads", "posting", "post", "reel", "reels", "story", "stories", "influencer", "content creation", "follower", "followers", "viral", "hashtag", "comment", "comments", "livestream", "streamer", "algorithm", "engagement", "sponsored post", "brand deal", "affiliate marketing", "meme page"),
    topics=(
        TopicSeed("posting", "Posting content", ("posting", "post", "reel", "story", "upload", "livestream")),
        TopicSeed("influencer", "Influencer business", ("influencer", "content creator", "brand deal", "sponsored", "affiliate")),
        TopicSeed("engagement", "Engagement and virality", ("viral", "engagement", "followers", "algorithm")),
        TopicSeed("conduct", "Online conduct", ("comment", "trolling", "harassment", "doxxing", "bullying", "privacy")),
        TopicSeed("monetisation", "Monetisation", ("monetisation", "monetization", "ads revenue", "creator fund", "subscription")),
    ),
    ambiguity=("content_context", "income_mix"),
    rules="social_media.yaml",
)
