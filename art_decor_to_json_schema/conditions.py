"""Typed cardinalities and the conditional-expression parser."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Union


Path = tuple[str, ...]
Scalar = Union[str, int, float, bool, None]


class ConversionError(ValueError):
    """An input definition cannot be converted without losing constraints."""


@dataclass(frozen=True)
class Cardinality:
    minimum: int
    maximum: int | None

    @property
    def repeated(self):
        return self.maximum is None or self.maximum > 1

    def __str__(self):
        return f"{self.minimum}..{'*' if self.maximum is None else self.maximum}"


@dataclass(frozen=True)
class Comparison:
    path: Path
    operator: str
    values: tuple[Scalar, ...]

    @property
    def references(self):
        return (self.path,)


@dataclass(frozen=True)
class Junction:
    operator: str
    terms: tuple[Expression, ...]

    @property
    def references(self):
        return tuple(path for term in self.terms for path in term.references)


Expression = Union[Comparison, Junction]


@dataclass(frozen=True)
class Branch:
    condition: Expression
    cardinality: Cardinality


@dataclass(frozen=True)
class CardinalityRule:
    base: Cardinality
    otherwise: Cardinality
    branches: tuple[Branch, ...] = ()
    contains: tuple[Expression, ...] = ()
    source_text: str = ""  # Retain the original wording for i18n documentation


# Quoted labels remain whole tokens, including parentheses and AND/OR inside them
TOKEN = re.compile(
    r'''\s*(==|!=|\(|\)|'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|[A-Za-z_]\w*(?:\.\w+)*|-?\d+(?:\.\d+)?)'''
)


class ExpressionParser:
    def __init__(self, value: str, normalize_path: Callable[[str], Path]):
        self.normalize_path = normalize_path
        self.tokens = []
        position = 0
        while position < len(value):
            match = TOKEN.match(value, position)
            if not match:
                if not value[position:].strip():
                    break
                raise ConversionError(f"Unsupported conditional expression near {value[position:]!r}")
            self.tokens.append(match.group(1))
            position = match.end()
        self.position = 0

    def peek(self):
        return self.tokens[self.position] if self.position < len(self.tokens) else None

    def take(self, expected=None):
        token = self.peek()
        if token is None or (expected is not None and token != expected):
            raise ConversionError(f"Expected {expected or 'a token'}, found {token!r}")
        self.position += 1
        return token

    def parse(self):
        result = self.disjunction()
        if self.peek() is not None:
            raise ConversionError(f"Unexpected conditional token {self.peek()!r}")
        return result

    def disjunction(self):
        # Parsing AND groups first gives AND higher precedence than OR.
        terms = [self.conjunction()]
        while self.peek() == "OR":
            self.take()
            terms.append(self.conjunction())
        return terms[0] if len(terms) == 1 else Junction("anyOf", tuple(terms))

    def conjunction(self):
        terms = [self.term()]
        while self.peek() == "AND":
            self.take()
            terms.append(self.term())
        return terms[0] if len(terms) == 1 else Junction("allOf", tuple(terms))

    def term(self):
        if self.peek() == "(":
            self.take()
            result = self.disjunction()
            self.take(")")
            return result
        path = self.normalize_path(self.take())
        operator = self.take()
        if operator not in {"==", "!="}:
            raise ConversionError(f"Unsupported comparison operator {operator!r}")
        # Parentheses after an operator denote alternative values for one field,
        # e.g. type == ('Study' OR 'Substudy'), rather than grouped comparisons.
        if self.peek() == "(":
            self.take()
            values = [self.literal()]
            while self.peek() == "OR":
                self.take()
                values.append(self.literal())
            self.take(")")
        else:
            values = [self.literal()]
        return Comparison(path, operator, tuple(values))

    def literal(self):
        value = self.take()
        if value[0] in "\"'":
            return re.sub(r"\\([\\'\"])", r"\1", value[1:-1])
        if value.lower() in {"null", "true", "false"}:
            return {"null": None, "true": True, "false": False}[value.lower()]
        try:
            return float(value) if "." in value else int(value)
        except ValueError:
            raise ConversionError(f"Expected a quoted value, boolean, number, or Null; found {value!r}")


def multiplicity(value: str) -> Cardinality:
    match = re.fullmatch(r"(\d+)\s*\.\.\s*(\d+|\*)", value.strip())
    if not match:
        raise ConversionError(f"Unsupported cardinality {value!r}")
    minimum = int(match[1])
    maximum = None if match[2] == "*" else int(match[2])
    if maximum is not None and maximum < minimum:
        raise ConversionError(f"Invalid cardinality {value!r}")
    return Cardinality(minimum, maximum)


def parse_cardinality(value: str, normalize_path: Callable[[str], Path]) -> CardinalityRule:
    def expression(text):
        return ExpressionParser(text, normalize_path).parse()

    if not re.search(r",\s*if\s+", value):
        head, separator, tail = value.partition(", containing at least one ")
        contains = tuple(expression(part) for part in re.split(
            r"\s+AND\s+containing at least one\s+", tail)) if separator else ()
        card = multiplicity(head)
        return CardinalityRule(card, card, contains=contains, source_text=value)
    branches = []

    # Semicolons separate clauses only outside quoted labels
    clauses = re.split(r''';(?=(?:[^'"]|'[^']*'|"[^"]*")*$)''', value)
    for clause in clauses[:-1]:
        match = re.fullmatch(r"\s*(\d+\s*\.\.\s*(?:\d+|\*))\s*,\s*if\s+(.+)", clause)
        if not match:
            raise ConversionError(f"Unsupported cardinality clause {clause!r}")
        branches.append(Branch(expression(match[2]), multiplicity(match[1])))
    last = re.fullmatch(r"\s*otherwise\s*,?\s*(\d+\s*\.\.\s*(?:\d+|\*))\s*", clauses[-1])
    if not branches or not last:
        raise ConversionError(f"Missing otherwise clause in cardinality {value!r}")
    otherwise = multiplicity(last[1])
    cards = [otherwise, *(branch.cardinality for branch in branches)]

    # For example, 1..* in one branch and 0..0 otherwise needs a 0..* base
    # Putting 1..* in the base would enforce that minimum in every branch
    maximum = None if any(card.maximum is None for card in cards) else max(card.maximum for card in cards)
    base = Cardinality(min(card.minimum for card in cards), maximum)
    return CardinalityRule(base, otherwise, tuple(branches), source_text=value)
