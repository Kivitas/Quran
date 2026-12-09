"""Entertainment, media and the arts."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="entertainment",
    label="Entertainment and media",
    description="Music, film, games, fiction, streaming and content creation, including recognised disagreements.",
    keywords=("entertainment", "music", "song", "songs", "singing", "instrument", "guitar", "piano", "movie", "film", "cinema", "series", "tv", "television", "anime", "manga", "comic", "video game", "videogame", "gaming", "streaming", "netflix", "spotify", "youtube", "podcast", "comedy", "meme", "memes", "photography", "drawing", "painting", "animation", "fiction", "novel", "story", "poem", "poetry", "dance", "dancing", "theatre", "theater", "content creator", "influencer", "streamer", "advertisement", "pornography", "porn", "adult content", "sexual content"),
    topics=(
        TopicSeed("music", "Music and instruments", ("music", "song", "singing", "instrument", "guitar", "piano", "violin", "drums", "spotify", "playlist")),
        TopicSeed("film", "Film and television", ("movie", "film", "series", "tv show", "netflix", "cinema", "documentary")),
        TopicSeed("games", "Video games", ("video game", "videogame", "gaming", "playstation", "xbox", "nintendo", "steam", "esports", "game character")),
        TopicSeed("anime", "Anime and manga", ("anime", "manga", "otaku", "japanese animation")),
        TopicSeed("fiction", "Fiction and storytelling", ("fiction", "novel", "story", "short story", "screenplay", "fictional", "character")),
        TopicSeed("visual_arts", "Photography and visual art", ("photography", "photograph", "drawing", "painting", "illustration", "animation", "digital art", "comic")),
        TopicSeed("comedy", "Comedy and memes", ("comedy", "stand-up", "meme", "memes", "joke", "satire", "parody")),
        TopicSeed("streaming", "Streaming and content creation", ("streaming", "streamer", "youtube", "twitch", "tiktok", "content creator", "influencer", "podcast")),
        TopicSeed("dance", "Dance and performance", ("dance", "dancing", "ballet", "performance", "theatre", "theater")),
        TopicSeed("pornography", "Pornography and sexual content", ("pornography", "porn", "adult content", "sexual content", "explicit content")),
        TopicSeed("sports_entertainment", "Sports as entertainment", ("watch football", "watch soccer", "watch sports", "stadium", "ticket")),
    ),
    ambiguity=("content_context",),
    rules="entertainment.yaml",
)
