"""The public ``quran.PORK`` checker."""

from __future__ import annotations

from typing import Any

from .config import Config
from .pork.engine import PORKEngine


class PORK(PORKEngine):
    """Primary interface to the quran library.

    >>> import quran
    >>> checker = quran.PORK()
    >>> result = checker.check("Is eating pork permissible?")
    >>> result.ruling.value
    'HARAM'
    """

    def __init__(self, madhhab: str = "general", **options: Any) -> None:
        config_keys = {key for key in Config.__dataclass_fields__}
        config_options = {key: options.pop(key) for key in list(options) if key in config_keys}
        if options:
            unknown = ", ".join(sorted(options))
            raise TypeError(f"Unknown PORK options: {unknown}")
        super().__init__(madhhab=madhhab, config=Config(**config_options))

    def __repr__(self) -> str:  # pragma: no cover - convenience
        return f"<quran.PORK madhhab={self.madhhab!r} rules={len(self.rules)}>"
