"""Batch analysis and machine-readable output."""

from __future__ import annotations

import json

import quran


def main() -> None:
    checker = quran.PORK()
    results = checker.batch_check(
        [
            "Is eating pork permissible?",
            "Is it permissible to develop software for a gambling platform?",
            "Is it permissible to work for a conventional bank?",
            "I do not eat pork.",
        ]
    )
    for result in results:
        payload = json.loads(result.to_json())
        print(payload["ruling"], "|", payload["domain"], "|", payload["query"])
        if payload["missing_information"]:
            print("   needs:", payload["missing_information"][0]["question"])


if __name__ == "__main__":
    main()
