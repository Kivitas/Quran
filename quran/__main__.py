"""``python -m quran`` entry point."""

from __future__ import annotations

from .integrations.cli import main

if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
