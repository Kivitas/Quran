"""Compare a question across the recognised schools."""

from __future__ import annotations

import quran


def main() -> None:
    checker = quran.PORK()
    comparison = checker.compare("Is music permissible?")
    print(comparison.to_text())


if __name__ == "__main__":
    main()
