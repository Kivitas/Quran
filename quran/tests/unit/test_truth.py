"""Three-valued logic primitives and expression parsing."""

from __future__ import annotations

import pytest

from quran.logic import parse
from quran.truth import FALSE, TRUE, UNKNOWN, t_and, t_iff, t_implies, t_not, t_or, t_unless, t_xor


def test_negation_table():
    assert t_not(TRUE) is FALSE
    assert t_not(FALSE) is TRUE
    assert t_not(UNKNOWN) is UNKNOWN


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        (TRUE, TRUE, TRUE),
        (TRUE, FALSE, FALSE),
        (TRUE, UNKNOWN, UNKNOWN),
        (FALSE, FALSE, FALSE),
        (FALSE, UNKNOWN, FALSE),
        (UNKNOWN, UNKNOWN, UNKNOWN),
    ],
)
def test_conjunction(left, right, expected):
    assert t_and(left, right) is expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        (TRUE, FALSE, TRUE),
        (FALSE, FALSE, FALSE),
        (FALSE, UNKNOWN, UNKNOWN),
        (TRUE, UNKNOWN, TRUE),
        (UNKNOWN, UNKNOWN, UNKNOWN),
    ],
)
def test_disjunction(left, right, expected):
    assert t_or(left, right) is expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [(TRUE, TRUE, TRUE), (TRUE, FALSE, FALSE), (FALSE, UNKNOWN, TRUE), (UNKNOWN, TRUE, TRUE)],
)
def test_implication(left, right, expected):
    assert t_implies(left, right) is expected


def test_xor_and_iff():
    assert t_xor(TRUE, FALSE) is TRUE
    assert t_xor(TRUE, TRUE) is FALSE
    assert t_iff(UNKNOWN, UNKNOWN) is TRUE
    assert t_iff(TRUE, UNKNOWN) is UNKNOWN


def test_unless_table():
    assert t_unless(TRUE, TRUE) is FALSE
    assert t_unless(TRUE, FALSE) is TRUE


def test_parse_functional_syntax():
    expression = parse('AND(domain_is("food"), NOT(pork_present()))')
    assert expression.describe() == "AND(domain_is('food'), NOT pork_present())"


def test_parse_infix_precedence():
    expression = parse('a() OR b() AND NOT c()')
    assert expression.describe() == "OR(a(), AND(b(), NOT c()))"


def test_parse_parentheses():
    expression = parse('(a() OR b()) AND c()')
    assert expression.describe() == "AND(OR(a(), b()), c())"


def test_parse_implication_is_right_associative():
    expression = parse("a() IMPLIES b() IMPLIES c()")
    assert expression.describe() == "IMPLIES(a(), IMPLIES(b(), c()))"


def test_parse_rejects_dangling_operator():
    from quran.exceptions import ParseError

    with pytest.raises(ParseError):
        parse("a() AND")


def test_evaluate_with_resolver():
    expression = parse('domain_is("food") AND NOT pork_present()')

    def resolver(name, args):
        if name == "domain_is":
            return TRUE if args[0] == "food" else FALSE
        if name == "pork_present":
            return FALSE
        return UNKNOWN

    # Predicate.evaluate takes evaluator.resolve; emulate the protocol.
    class EvaluatorLike:
        def resolve(self, name, args):
            return resolver(name, args)

    assert expression.evaluate(EvaluatorLike()) is TRUE


def test_truth_tables_registry():
    from quran.logic import TRUTH_TABLES

    assert {"AND", "OR", "NOT"}.issubset(TRUTH_TABLES)
    assert str(TRUTH_TABLES["AND"]).find("UNKNOWN") != -1


def test_dependency_graph_orders_dependencies_first():
    from quran.logic import DependencyGraph

    graph = DependencyGraph()
    graph.add("C", ["B"])
    graph.add("B", ["A"])
    graph.add("A", [])
    order = graph.order()
    assert order.index("A") < order.index("B") < order.index("C")


def test_dependency_graph_detects_cycles():
    from quran.exceptions import CircularDependencyError
    from quran.logic import DependencyGraph

    graph = DependencyGraph()
    graph.add("A", ["B"])
    graph.add("B", ["A"])
    with pytest.raises(CircularDependencyError):
        graph.order()
