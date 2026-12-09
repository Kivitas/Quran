"""The same topic, different modes of involvement."""

from __future__ import annotations

import quran

QUERIES = [
    "I am gambling.",
    "I am writing an article about gambling.",
    "I am teaching children why gambling is prohibited.",
    "I am selling gambling equipment.",
    "I am researching gambling addiction.",
    "I am preventing my friend from gambling.",
    "I was forced to gamble.",
]


def main() -> None:
    checker = quran.PORK()
    print(f"{'RULING':<26}{'MODE':<15}QUERY")
    print("-" * 100)
    for query in QUERIES:
        result = checker.check(query)
        mode = result.context.get("mode", "")
        print(f"{result.ruling.value:<26}{mode:<15}{query}")


if __name__ == "__main__":
    main()
