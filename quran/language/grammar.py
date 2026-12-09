"""Grammar helpers: closed-class lexicons and shallow chunking."""

from __future__ import annotations

from dataclasses import dataclass

DETERMINERS = {"a", "an", "the", "this", "that", "these", "those", "my", "your", "his", "her", "our", "their", "some", "any", "every", "each", "no"}
PREPOSITIONS = {
    "in", "on", "at", "by", "for", "with", "without", "from", "to", "of", "about", "into",
    "onto", "over", "under", "through", "during", "before", "after", "between", "against",
    "toward", "towards", "upon", "via", "as", "like", "per", "within", "outside", "inside",
}
PRONOUNS = {
    "i", "me", "my", "mine", "myself", "you", "your", "yours", "yourself", "he", "him", "his",
    "she", "her", "hers", "it", "its", "itself", "we", "us", "our", "ours", "they", "them",
    "their", "theirs", "themselves", "who", "whom", "whose", "which", "what", "someone",
    "somebody", "anyone", "anybody", "everyone", "nobody", "none",
}
FIRST_PERSON = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves"}
THIRD_PERSON = {"he", "him", "his", "she", "her", "hers", "they", "them", "their", "theirs", "my friend", "my colleague", "someone", "somebody"}
AUXILIARIES = {
    "am", "is", "are", "was", "were", "be", "been", "being", "do", "does", "did", "have", "has",
    "had", "can", "could", "may", "might", "will", "would", "shall", "should", "must", "need",
    "ought", "going", "able", "allowed", "permitted",
}
MODALS = {"can", "could", "may", "might", "will", "would", "shall", "should", "must"}
CONJUNCTIONS = {"and", "or", "but", "because", "since", "so", "although", "though", "while", "if", "unless", "when", "whether", "nor", "yet"}
SUBORDINATORS = {"if", "unless", "when", "whenever", "because", "since", "although", "though", "while", "whereas", "whether", "after", "before", "until", "once", "provided", "assuming", "suppose", "supposing"}

VERB_SUFFIXES = ("ing", "ed", "es", "s")
NOUN_SUFFIXES = ("tion", "sion", "ment", "ness", "ity", "ance", "ence", "ism", "ist", "er", "or", "ship", "hood")


@dataclass(frozen=True)
class Chunk:
    text: str
    head: str
    kind: str
    start: int
    end: int


def is_verb_like(word: str) -> bool:
    lower = word.lower()
    return lower in AUXILIARIES or lower.endswith(VERB_SUFFIXES) or lower in {
        "eat", "drink", "sell", "buy", "make", "write", "develop", "build", "use", "work",
        "watch", "listen", "play", "read", "teach", "study", "research", "invest", "help",
        "support", "promote", "prevent", "avoid", "give", "take", "pay", "earn", "own",
        "wear", "keep", "share", "post", "download", "install", "hack", "test", "trade",
        "gamble", "lie", "steal", "smoke", "fast", "pray", "donate", "travel", "drive",
    }


def is_noun_like(word: str) -> bool:
    lower = word.lower()
    if lower in PRONOUNS or lower in DETERMINERS or lower in PREPOSITIONS:
        return False
    return not is_verb_like(word) and (len(lower) > 2 or lower.endswith("s"))


def noun_phrases(tokens: list[str]) -> list[Chunk]:
    """Extract simple noun phrases (determiner? adjective* noun)."""
    phrases: list[Chunk] = []
    current: list[str] = []
    start = 0
    for index, token in enumerate(tokens):
        lower = token.lower()
        if lower in DETERMINERS or lower in {"very", "free", "online", "digital", "islamic", "conventional", "halal", "haram", "small", "large", "new", "old"}:
            if current:
                phrases.append(Chunk(" ".join(current), current[-1], "NP", start, index))
                current = []
            current = [token]
            start = index
        elif is_noun_like(token):
            if not current:
                start = index
            current.append(token)
        else:
            if current:
                phrases.append(Chunk(" ".join(current), current[-1], "NP", start, index))
            current = []
    if current:
        phrases.append(Chunk(" ".join(current), current[-1], "NP", start, len(tokens)))
    return phrases


def verb_phrases(tokens: list[str]) -> list[Chunk]:
    phrases: list[Chunk] = []
    for index, token in enumerate(tokens):
        if is_verb_like(token):
            phrases.append(Chunk(token, token, "VP", index, index + 1))
    return phrases


def head_noun(phrase: str) -> str:
    tokens = [t for t in phrase.split() if t]
    for token in reversed(tokens):
        if is_noun_like(token):
            return token.lower()
    return tokens[-1].lower() if tokens else ""
