"""A small typed logical expression language used by PORK rules.

Expressions are immutable dataclasses.  They can be built fluently::

    from quran.logic import AND, OR, NOT, Predicate

    expr = AND(Predicate("domain_is", "food"), NOT(Predicate("role_is", "discussing")))

or parsed from the declarative DSL stored in the knowledge base::

    parse('domain_is("food") AND NOT role_is("discussing")')

Evaluation is delegated to :class:`quran.logic.evaluator.Evaluator`, which owns
the predicate registry and the variable bindings for quantifiers.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from typing import Any, cast

from ..exceptions import ParseError
from .operators import (
    TruthValue,
    t_and,
    t_exists,
    t_forall,
    t_iff,
    t_implies,
    t_not,
    t_only_if,
    t_or,
    t_unless,
    t_xor,
)


class Expr:
    """Base class for logical expressions."""

    def evaluate(self, evaluator: Any) -> TruthValue:  # pragma: no cover - interface
        raise NotImplementedError

    def walk(self) -> Iterator[Expr]:
        yield self

    def variables(self) -> set[str]:
        found: set[str] = set()
        for node in self.walk():
            if isinstance(node, Predicate):
                for arg in node.args:
                    if isinstance(arg, Ref):
                        found.add(arg.name)
        return found

    def to_dict(self) -> dict[str, Any]:  # pragma: no cover - interface
        raise NotImplementedError

    def describe(self) -> str:
        return format_expr(self)

    # Fluent constructors -------------------------------------------------
    def __and__(self, other: Expr) -> Expr:
        return And(self, other)

    def __or__(self, other: Expr) -> Expr:
        return Or(self, other)

    def __invert__(self) -> Expr:
        return Not(self)

    def __rshift__(self, other: Expr) -> Expr:
        return Implies(self, other)


@dataclass(frozen=True)
class Const(Expr):
    """Constant truth value."""

    value: TruthValue

    def evaluate(self, evaluator: Any) -> TruthValue:
        return self.value

    def to_dict(self) -> dict[str, Any]:
        return {"const": self.value.value}


@dataclass(frozen=True)
class Ref:
    """A quantified variable reference used as a predicate argument."""

    name: str

    def to_dict(self) -> dict[str, Any]:
        return {"ref": self.name}


@dataclass(frozen=True)
class DomainRef:
    """A named domain supplied by the evaluator (e.g. mentioned entities)."""

    name: str

    def to_dict(self) -> dict[str, Any]:
        return {"domain": self.name}


@dataclass(frozen=True)
class Predicate(Expr):
    """A named predicate applied to literal or variable arguments."""

    name: str
    args: tuple[Any, ...] = ()

    def __init__(self, name: str, *args: Any) -> None:
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "args", tuple(args))

    def evaluate(self, evaluator: Any) -> TruthValue:
        resolved = tuple(
            evaluator.variables[arg.name]
            if isinstance(arg, Ref) and arg.name in evaluator.variables
            else arg
            for arg in self.args
        )
        return evaluator.resolve(self.name, resolved)

    def to_dict(self) -> dict[str, Any]:
        return {
            "predicate": self.name,
            "args": [a.to_dict() if isinstance(a, (Ref, DomainRef)) else a for a in self.args],
        }


@dataclass(frozen=True)
class Not(Expr):
    operand: Expr

    def evaluate(self, evaluator: Any) -> TruthValue:
        return t_not(self.operand.evaluate(evaluator))

    def walk(self) -> Iterator[Expr]:
        yield self
        yield from self.operand.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"not": self.operand.to_dict()}


@dataclass(frozen=True)
class And(Expr):
    operands: tuple[Expr, ...] = field(default_factory=tuple)

    def __init__(self, *operands: Expr) -> None:
        object.__setattr__(self, "operands", tuple(operands))

    def evaluate(self, evaluator: Any) -> TruthValue:
        return t_and(*(op.evaluate(evaluator) for op in self.operands))

    def walk(self) -> Iterator[Expr]:
        yield self
        for op in self.operands:
            yield from op.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"and": [op.to_dict() for op in self.operands]}


@dataclass(frozen=True)
class Or(Expr):
    operands: tuple[Expr, ...] = field(default_factory=tuple)

    def __init__(self, *operands: Expr) -> None:
        object.__setattr__(self, "operands", tuple(operands))

    def evaluate(self, evaluator: Any) -> TruthValue:
        return t_or(*(op.evaluate(evaluator) for op in self.operands))

    def walk(self) -> Iterator[Expr]:
        yield self
        for op in self.operands:
            yield from op.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"or": [op.to_dict() for op in self.operands]}


@dataclass(frozen=True)
class Xor(Expr):
    operands: tuple[Expr, ...] = field(default_factory=tuple)

    def __init__(self, *operands: Expr) -> None:
        object.__setattr__(self, "operands", tuple(operands))

    def evaluate(self, evaluator: Any) -> TruthValue:
        return t_xor(*(op.evaluate(evaluator) for op in self.operands))

    def walk(self) -> Iterator[Expr]:
        yield self
        for op in self.operands:
            yield from op.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"xor": [op.to_dict() for op in self.operands]}


@dataclass(frozen=True)
class Implies(Expr):
    antecedent: Expr
    consequent: Expr

    def evaluate(self, evaluator: Any) -> TruthValue:
        return t_implies(self.antecedent.evaluate(evaluator), self.consequent.evaluate(evaluator))

    def walk(self) -> Iterator[Expr]:
        yield self
        yield from self.antecedent.walk()
        yield from self.consequent.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"implies": [self.antecedent.to_dict(), self.consequent.to_dict()]}


@dataclass(frozen=True)
class Iff(Expr):
    left: Expr
    right: Expr

    def evaluate(self, evaluator: Any) -> TruthValue:
        return t_iff(self.left.evaluate(evaluator), self.right.evaluate(evaluator))

    def walk(self) -> Iterator[Expr]:
        yield self
        yield from self.left.walk()
        yield from self.right.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"iff": [self.left.to_dict(), self.right.to_dict()]}


@dataclass(frozen=True)
class Unless(Expr):
    """``value unless exception``; the exception defeats the value."""

    value: Expr
    exception: Expr

    def evaluate(self, evaluator: Any) -> TruthValue:
        return t_unless(self.value.evaluate(evaluator), self.exception.evaluate(evaluator))

    def walk(self) -> Iterator[Expr]:
        yield self
        yield from self.value.walk()
        yield from self.exception.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"unless": [self.value.to_dict(), self.exception.to_dict()]}


@dataclass(frozen=True)
class OnlyIf(Expr):
    value: Expr
    condition: Expr

    def evaluate(self, evaluator: Any) -> TruthValue:
        return t_only_if(self.value.evaluate(evaluator), self.condition.evaluate(evaluator))

    def walk(self) -> Iterator[Expr]:
        yield self
        yield from self.value.walk()
        yield from self.condition.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"only_if": [self.value.to_dict(), self.condition.to_dict()]}


@dataclass(frozen=True)
class Because(Expr):
    """Justification wrapper: evaluates the claim and records the reason."""

    claim: Expr
    reason: Expr

    def evaluate(self, evaluator: Any) -> TruthValue:
        # The reason is evidence, not a truth condition; it is evaluated so the
        # trace records it, but it never flips the claim.
        evaluator.observe(self.reason)
        return self.claim.evaluate(evaluator)

    def walk(self) -> Iterator[Expr]:
        yield self
        yield from self.claim.walk()
        yield from self.reason.walk()

    def to_dict(self) -> dict[str, Any]:
        return {"because": [self.claim.to_dict(), self.reason.to_dict()]}


@dataclass(frozen=True)
class ForAll(Expr):
    variable: str
    over: Any
    body: Expr

    def evaluate(self, evaluator: Any) -> TruthValue:
        values = evaluator.domain(self.over)
        if values is None:
            return TruthValue.UNKNOWN
        results = []
        for value in values:
            evaluator.push(self.variable, value)
            try:
                results.append(self.body.evaluate(evaluator))
            finally:
                evaluator.pop(self.variable)
        return t_forall(results)

    def walk(self) -> Iterator[Expr]:
        yield self
        yield from self.body.walk()

    def to_dict(self) -> dict[str, Any]:
        over = self.over.to_dict() if isinstance(self.over, DomainRef) else list(self.over)
        return {"for_all": {"variable": self.variable, "over": over, "body": self.body.to_dict()}}


@dataclass(frozen=True)
class Exists(Expr):
    variable: str
    over: Any
    body: Expr

    def evaluate(self, evaluator: Any) -> TruthValue:
        values = evaluator.domain(self.over)
        if values is None:
            return TruthValue.UNKNOWN
        results = []
        for value in values:
            evaluator.push(self.variable, value)
            try:
                results.append(self.body.evaluate(evaluator))
            finally:
                evaluator.pop(self.variable)
        return t_exists(results)

    def walk(self) -> Iterator[Expr]:
        yield self
        yield from self.body.walk()

    def to_dict(self) -> dict[str, Any]:
        over = self.over.to_dict() if isinstance(self.over, DomainRef) else list(self.over)
        return {"exists": {"variable": self.variable, "over": over, "body": self.body.to_dict()}}


# ---------------------------------------------------------------------------
# Factory helpers (the public operator vocabulary)
# ---------------------------------------------------------------------------


def AND(*operands: Expr) -> Expr:
    operands = tuple(_coerce(o) for o in operands)
    if len(operands) == 1:
        return operands[0]
    return And(*operands)


def OR(*operands: Expr) -> Expr:
    operands = tuple(_coerce(o) for o in operands)
    if len(operands) == 1:
        return operands[0]
    return Or(*operands)


def NOT(operand: Expr) -> Expr:
    return Not(_coerce(operand))


def XOR(*operands: Expr) -> Expr:
    return Xor(*(_coerce(o) for o in operands))


def IMPLIES(antecedent: Expr, consequent: Expr) -> Expr:
    return Implies(_coerce(antecedent), _coerce(consequent))


def IFF(left: Expr, right: Expr) -> Expr:
    return Iff(_coerce(left), _coerce(right))


def IF(antecedent: Expr, consequent: Expr) -> Expr:
    return Implies(_coerce(antecedent), _coerce(consequent))


def UNLESS(value: Expr, exception: Expr) -> Expr:
    return Unless(_coerce(value), _coerce(exception))


EXCEPT = UNLESS


def ONLY_IF(value: Expr, condition: Expr) -> Expr:
    return OnlyIf(_coerce(value), _coerce(condition))


def BECAUSE(claim: Expr, reason: Expr) -> Expr:
    return Because(_coerce(claim), _coerce(reason))


def FOR_ALL(variable: str, over: Any, body: Expr) -> Expr:
    return ForAll(variable, over, _coerce(body))


def EXISTS(variable: str, over: Any, body: Expr) -> Expr:
    return Exists(variable, over, _coerce(body))


def _coerce(value: Any) -> Expr:
    if isinstance(value, Expr):
        return value
    if isinstance(value, bool):
        return Const(TruthValue.from_bool(value))
    raise TypeError(f"Expected a logical expression, got {type(value).__name__}")


# ---------------------------------------------------------------------------
# DSL parser
# ---------------------------------------------------------------------------

_OPERATORS = {
    "AND": AND,
    "OR": OR,
    "NOT": NOT,
    "XOR": XOR,
    "IMPLIES": IMPLIES,
    "IFF": IFF,
    "IF": IF,
    "UNLESS": UNLESS,
    "EXCEPT": EXCEPT,
    "ONLY_IF": ONLY_IF,
    "BECAUSE": BECAUSE,
}


class _Tokenizer:
    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0
        self.tokens: list[tuple[str, str]] = []

    def run(self) -> list[tuple[str, str]]:
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            if ch.isspace():
                self.pos += 1
            elif ch in "(),":
                self.tokens.append((ch, ch))
                self.pos += 1
            elif ch in "\"'":
                quote = ch
                self.pos += 1
                start = self.pos
                while self.pos < len(self.text) and self.text[self.pos] != quote:
                    if self.text[self.pos] == "\\":
                        self.pos += 1
                    self.pos += 1
                if self.pos >= len(self.text):
                    raise ParseError(f"Unterminated string literal in {self.text!r}")
                self.tokens.append(("string", self.text[start : self.pos]))
                self.pos += 1
            elif ch.isdigit() or (ch == "-" and self.pos + 1 < len(self.text) and self.text[self.pos + 1].isdigit()):
                start = self.pos
                self.pos += 1
                while self.pos < len(self.text) and (self.text[self.pos].isdigit() or self.text[self.pos] == "."):
                    self.pos += 1
                self.tokens.append(("number", self.text[start : self.pos]))
            elif ch.isalpha() or ch == "_":
                start = self.pos
                while self.pos < len(self.text) and (self.text[self.pos].isalnum() or self.text[self.pos] in "_."):
                    self.pos += 1
                self.tokens.append(("ident", self.text[start : self.pos]))
            else:
                raise ParseError(f"Unexpected character {ch!r} in expression {self.text!r}")
        self.tokens.append(("eof", ""))
        return self.tokens


class _Parser:
    def __init__(self, text: str) -> None:
        self.text = text
        self.tokens = _Tokenizer(text).run()
        self.index = 0

    def peek(self) -> tuple[str, str]:
        return self.tokens[self.index]

    def advance(self) -> tuple[str, str]:
        token = self.tokens[self.index]
        self.index += 1
        return token

    def expect(self, kind: str) -> str:
        token_kind, value = self.advance()
        if token_kind != kind:
            raise ParseError(f"Expected {kind!r} but found {value!r} in {self.text!r}")
        return value

    def parse(self) -> Expr:
        expr = self.parse_expr()
        if self.peek()[0] != "eof":
            raise ParseError(f"Trailing input {self.peek()[1]!r} in expression {self.text!r}")
        return expr

    def parse_expr(self) -> Expr:
        return self.parse_implication()

    def parse_implication(self) -> Expr:
        left = self.parse_or()
        if self.peek() == ("ident", "IMPLIES"):
            self.advance()
            return IMPLIES(left, self.parse_implication())
        return left

    def parse_or(self) -> Expr:
        left = self.parse_and()
        while self.peek() == ("ident", "OR"):
            self.advance()
            left = OR(left, self.parse_and())
        return left

    def parse_and(self) -> Expr:
        left = self.parse_unary()
        while self.peek()[0] == "ident" and self.peek()[1] in ("AND", "XOR"):
            operator = self.advance()[1]
            right = self.parse_unary()
            left = AND(left, right) if operator == "AND" else XOR(left, right)
        return left

    def parse_unary(self) -> Expr:
        if self.peek() == ("ident", "NOT"):
            self.advance()
            return NOT(self.parse_unary())
        return self.parse_primary()

    def parse_primary(self) -> Expr:
        kind, value = self.peek()
        if kind == "(":
            self.advance()
            expr = self.parse_expr()
            self.expect(")")
            return expr
        if kind == "ident" and value in ("TRUE", "FALSE"):
            self.advance()
            return Const(TruthValue.TRUE if value == "TRUE" else TruthValue.FALSE)
        if kind != "ident":
            raise ParseError(f"Unexpected token {value!r} in {self.text!r}")
        name = self.advance()[1]
        args: list[Any] = []
        if self.peek()[0] == "(":
            self.advance()
            if self.peek()[0] != ")":
                while True:
                    args.append(self.parse_arg())
                    if self.peek()[0] == ",":
                        self.advance()
                        continue
                    break
            self.expect(")")
        if name in _OPERATORS and args:
            return self._apply_operator(name, args)
        if name in ("FOR_ALL", "EXISTS") and args:
            return self._apply_quantifier(name, args)
        return Predicate(name, *args)

    def parse_arg(self) -> Any:
        kind, value = self.peek()
        if kind == "string":
            self.advance()
            return value
        if kind == "number":
            self.advance()
            return float(value) if "." in value else int(value)
        if kind == "ident":
            if self.peek()[1] in ("TRUE", "FALSE"):
                self.advance()
                return value == "TRUE"
            return self.parse_expr()
        raise ParseError(f"Unexpected argument {value!r} in {self.text!r}")

    def _apply_operator(self, name: str, args: list[Any]) -> Expr:
        expected = {
            "NOT": (1, 1),
            "IMPLIES": (2, 2),
            "IF": (2, 2),
            "IFF": (2, 2),
            "UNLESS": (2, 2),
            "EXCEPT": (2, 2),
            "ONLY_IF": (2, 2),
            "BECAUSE": (2, 2),
            "XOR": (2, 10),
            "AND": (1, 20),
            "OR": (1, 20),
        }[name]
        if not expected[0] <= len(args) <= expected[1]:
            raise ParseError(f"{name} expects {expected[0]}..{expected[1]} operands, got {len(args)}")
        coerced = [_coerce(a) for a in args]
        if name == "NOT":
            return NOT(coerced[0])
        operator = cast(Callable[..., Expr], _OPERATORS[name])
        return operator(*coerced)

    def _apply_quantifier(self, name: str, args: list[Any]) -> Expr:
        if len(args) != 3:
            raise ParseError(f"{name} expects (variable, domain, body)")
        variable, domain, body = args
        if not isinstance(variable, str) or not isinstance(body, Expr):
            raise ParseError(f"Invalid quantifier arguments for {name}")
        if isinstance(domain, Predicate) and not domain.args:
            domain = DomainRef(domain.name)
        if not isinstance(domain, DomainRef) and not isinstance(domain, (list, tuple)):
            raise ParseError(f"{name} domain must be a list or a domain reference")
        return (FOR_ALL if name == "FOR_ALL" else EXISTS)(variable, domain, body)


def parse(text: str) -> Expr:
    """Parse the PORK rule DSL into an expression tree."""
    if not isinstance(text, str) or not text.strip():
        raise ParseError("Empty logical expression")
    return _Parser(text.strip()).parse()


# ---------------------------------------------------------------------------
# Formatting / auditing
# ---------------------------------------------------------------------------


def format_expr(expr: Expr) -> str:
    if isinstance(expr, Const):
        return expr.value.value
    if isinstance(expr, Predicate):
        args = ", ".join(repr(a) if isinstance(a, str) else _format_arg(a) for a in expr.args)
        return f"{expr.name}({args})"
    if isinstance(expr, Not):
        return f"NOT {format_expr(expr.operand)}"
    if isinstance(expr, And):
        return "AND(" + ", ".join(format_expr(o) for o in expr.operands) + ")"
    if isinstance(expr, Or):
        return "OR(" + ", ".join(format_expr(o) for o in expr.operands) + ")"
    if isinstance(expr, Xor):
        return "XOR(" + ", ".join(format_expr(o) for o in expr.operands) + ")"
    if isinstance(expr, Implies):
        return f"IMPLIES({format_expr(expr.antecedent)}, {format_expr(expr.consequent)})"
    if isinstance(expr, Iff):
        return f"IFF({format_expr(expr.left)}, {format_expr(expr.right)})"
    if isinstance(expr, Unless):
        return f"UNLESS({format_expr(expr.value)}, {format_expr(expr.exception)})"
    if isinstance(expr, OnlyIf):
        return f"ONLY_IF({format_expr(expr.value)}, {format_expr(expr.condition)})"
    if isinstance(expr, Because):
        return f"BECAUSE({format_expr(expr.claim)}, {format_expr(expr.reason)})"
    if isinstance(expr, ForAll):
        return f"FOR_ALL({expr.variable}, {expr.over}, {format_expr(expr.body)})"
    if isinstance(expr, Exists):
        return f"EXISTS({expr.variable}, {expr.over}, {format_expr(expr.body)})"
    return repr(expr)  # pragma: no cover


def _format_arg(arg: Any) -> str:
    if isinstance(arg, Ref):
        return f"${arg.name}"
    if isinstance(arg, DomainRef):
        return f"@{arg.name}"
    if isinstance(arg, (list, tuple)):
        return "[" + ", ".join(repr(a) for a in arg) + "]"
    if isinstance(arg, Expr):
        return format_expr(arg)
    return repr(arg)


def predicate_names(expr: Expr) -> list[str]:
    """Return predicate names in deterministic traversal order."""
    seen: set[str] = set()
    ordered: list[str] = []
    for node in expr.walk():
        if isinstance(node, Predicate) and node.name not in seen:
            seen.add(node.name)
            ordered.append(node.name)
    return ordered
