"""Basic classification and explanation."""

from __future__ import annotations

import quran


def main() -> None:
    checker = quran.PORK()
    for query in (
        "Is eating pork permissible?",
        "Is drinking alcohol permissible?",
        "Is music permissible?",
        "Can I eat gelatin?",
    ):
        result = checker.check(query)
        print(f"{result.ruling.value:<25} {query}")
        print(f"  {result.explanation}\n")


if __name__ == "__main__":
    main()
