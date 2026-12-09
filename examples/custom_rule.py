"""Add a local rule for a policy the bundled rule set does not cover."""

from __future__ import annotations

import quran


def main() -> None:
    checker = quran.PORK()
    checker.register_rule(
        {
            "id": "LOCAL_GELATIN_POLICY",
            "domain": "food",
            "topic": "gelatin",
            "ruling": "INSUFFICIENT_INFORMATION",
            "when": 'entity_matches("gelatin") AND NOT disclosure_known()',
            "description": "Local policy: require the gelatin source before classifying it.",
            "priority": 800,
            "scope": "override",
        }
    )

    result = checker.check("Can I eat gelatin?")
    print(result.ruling.value)
    print(result.explanation)
    print("matched:", ", ".join(rule.rule_id for rule in result.matched_rules))

    checker.remove_rule("LOCAL_GELATIN_POLICY")


if __name__ == "__main__":
    main()
