"""CLI smoke tests."""

from __future__ import annotations

import json

from quran.integrations.cli import main


def test_cli_check(capsys):
    assert main(["check", "Is eating pork permissible?"]) == 0
    output = capsys.readouterr().out
    assert "HARAM" in output


def test_cli_check_json(capsys):
    assert main(["check", "Is eating pork permissible?", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ruling"] == "HARAM"


def test_cli_analyze(capsys):
    assert main(["analyze", "Is gambling permissible?", "--verbosity", "1"]) == 0
    output = capsys.readouterr().out
    assert "PORK" in output
    assert "Classification" in output


def test_cli_compare(capsys):
    assert main(["compare", "Is music permissible?", "--all-schools"]) == 0
    output = capsys.readouterr().out
    assert "COMPARATIVE" in output


def test_cli_truth_tables(capsys):
    assert main(["truth-tables", "AND"]) == 0
    assert "TRUE" in capsys.readouterr().out


def test_cli_version(capsys):
    assert main(["version"]) == 0
    assert "PORK" in capsys.readouterr().out


def test_cli_rules_validate(capsys):
    assert main(["rules", "validate"]) == 0
    output = capsys.readouterr().out
    assert "rule" in output.lower()


def test_cli_rules_list(capsys):
    assert main(["rules", "list", "--domain", "food"]) == 0
    assert "FOOD_PORK_HARAM" in capsys.readouterr().out


def test_cli_knowledge_search(capsys):
    assert main(["knowledge", "search", "pork"]) == 0
    assert "Pork" in capsys.readouterr().out


def test_cli_diagnostics(capsys):
    assert main(["diagnostics"]) == 0
    assert "Rules:" in capsys.readouterr().out


def test_cli_invalid_query_returns_error(capsys):
    assert main(["rules", "show", "NO_SUCH_RULE"]) == 2
    assert "error" in capsys.readouterr().err.lower()
