"""Command-line interface for quran/PORK."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence

from ..constants import ENGINE_NAME, MADHHABS, __version__
from ..core import PORK
from ..exceptions import QuranError

_COLORS = {
    "HALAL": "32",
    "MUBAH": "32",
    "MANDUB": "36",
    "MUSTAHABB": "36",
    "WAJIB": "33",
    "FARD": "33",
    "MAKRUH": "35",
    "HARAM": "31",
    "MASHBOOH": "35",
    "DISPUTED": "35",
    "UNKNOWN": "34",
    "INSUFFICIENT_INFORMATION": "34",
    "NOT_APPLICABLE": "37",
}


def _use_color() -> bool:
    return sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def _paint(text: str, code: str) -> str:
    if not _use_color():
        return text
    return f"\033[{code}m{text}\033[0m"


def _paint_ruling(ruling: str) -> str:
    return _paint(ruling, _COLORS.get(ruling, "37"))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quran",
        description="Deterministic Islamic contextual reasoning (PORK). Research tool, not a fatwa service.",
    )
    parser.add_argument("--version", action="version", version=f"{ENGINE_NAME} {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="Classify one question")
    check.add_argument("query")
    check.add_argument("--madhhab", default="general", choices=[*MADHHABS, "general"])
    check.add_argument("--json", action="store_true", help="Emit JSON")

    analyze = sub.add_parser("analyze", help="Full analysis report")
    analyze.add_argument("query")
    analyze.add_argument("--madhhab", default="general", choices=[*MADHHABS, "general"])
    analyze.add_argument("--verbosity", type=int, default=2, choices=[0, 1, 2, 3])
    analyze.add_argument("--json", action="store_true")

    compare = sub.add_parser("compare", help="Compare schools")
    compare.add_argument("query")
    compare.add_argument("--madhhab", action="append", dest="madhhabs", choices=list(MADHHABS))
    compare.add_argument("--all-schools", action="store_true")
    compare.add_argument("--json", action="store_true")

    knowledge = sub.add_parser("knowledge", help="Inspect the knowledge base")
    knowledge_sub = knowledge.add_subparsers(dest="action", required=True)
    search = knowledge_sub.add_parser("search")
    search.add_argument("term")
    search.add_argument("--limit", type=int, default=10)
    topic = knowledge_sub.add_parser("topic")
    topic.add_argument("name")
    knowledge_sub.add_parser("topics")
    knowledge_sub.add_parser("validate")

    rules = sub.add_parser("rules", help="Inspect and validate rules")
    rules_sub = rules.add_subparsers(dest="action", required=True)
    rules_sub.add_parser("validate")
    rules_list = rules_sub.add_parser("list")
    rules_list.add_argument("--domain")
    rules_list.add_argument("--topic")
    rules_show = rules_sub.add_parser("show")
    rules_show.add_argument("rule_id")

    diagnostics = sub.add_parser("diagnostics", help="Engine statistics")
    diagnostics.add_argument("--json", action="store_true")

    tables = sub.add_parser("truth-tables", help="Print three-valued truth tables")
    tables.add_argument("operator", nargs="?", default="AND", choices=["AND", "OR", "NOT", "IMPLIES", "XOR", "UNLESS", "ONLY_IF"])

    sub.add_parser("version", help="Show version")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "version":
            print(f"{ENGINE_NAME} {__version__}")
            return 0
        if args.command == "truth-tables":
            from ..logic.truth_tables import format_table

            print(format_table(args.operator))
            return 0

        checker = PORK()
        if args.command == "check":
            result = checker.check(args.query, verbosity=1)
            if args.json:
                print(result.to_json())
            else:
                print(f"{_paint_ruling(result.ruling.value)}  [{result.domain or 'unknown'}]")
                print(result.explanation)
            return 0

        if args.command == "analyze":
            checker.set_madhhab(args.madhhab)
            result = checker.check(args.query, verbosity=args.verbosity)
            print(result.to_json() if args.json else result.to_text())
            return 0

        if args.command == "compare":
            schools = args.madhhabs or (None if args.all_schools else None)
            comparison = checker.compare(args.query, madhhabs=schools)
            print(comparison.to_json() if args.json else comparison.to_text())
            return 0

        if args.command == "knowledge":
            if args.action == "search":
                hits = checker.knowledge.search(args.term, limit=args.limit)
                if not hits:
                    print("No matches.")
                for hit in hits:
                    print(f"{hit.score:0.2f}  {hit.entity.label} ({hit.entity.id})  via {hit.matched_on}")
                return 0
            if args.action == "topic":
                data = checker.knowledge.get_topic(args.name)
                print(json.dumps(data, indent=2) if data else f"Unknown topic {args.name!r}")
                return 0
            if args.action == "topics":
                for topic in checker.knowledge.topics():
                    print(f"{topic.id:<32} {topic.label}")
                return 0
            if args.action == "validate":
                print(checker.knowledge.validate().to_text())
                return 0

        if args.command == "rules":
            if args.action == "validate":
                print(checker.rules.validate().to_text())
                return 0
            if args.action == "list":
                for rule in checker.rules.find(domain=args.domain, topic=args.topic):
                    print(f"{rule.id:<38} {rule.ruling.value:<24} {rule.domain}")
                return 0
            if args.action == "show":
                print(json.dumps(checker.explain_rule(args.rule_id), indent=2))
                return 0

        if args.command == "diagnostics":
            if args.json:
                print(json.dumps(checker.diagnostics.to_dict(), indent=2, default=str))
            else:
                print(checker.diagnostics.report())
            return 0

        parser.print_help()
        return 1
    except QuranError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
