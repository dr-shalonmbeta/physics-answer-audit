"""A whitelisted expression parser.

``sympy.sympify`` evaluates its input as Python, so it must never see text written by a model.
This parser walks the syntax tree and accepts only arithmetic and named functions.
"""
import ast

import sympy as sp

FUNCTIONS = {f.__name__: f for f in (
    sp.sin, sp.cos, sp.tan, sp.sinh, sp.cosh, sp.tanh, sp.coth, sp.exp, sp.log, sp.sqrt,
    sp.asin, sp.acos, sp.atan, sp.gamma, sp.erf, sp.erfc)}
FUNCTIONS |= {"ln": sp.log, "abs": sp.Abs}
CONSTANTS = {"pi": sp.pi, "I": sp.I}
MAX_LENGTH, MAX_EXPONENT = 2000, 100


class ParseError(ValueError):
    """The text is not an acceptable expression."""


def make_symbols(kinds):
    """Create symbols from {name: 'real' | 'positive' | 'integer'} (integers are positive)."""
    flags = {"real": {"real": True}, "positive": {"positive": True},
             "integer": {"integer": True, "positive": True}}
    try:
        return {n: sp.Symbol(n, **flags[k]) for n, k in kinds.items()}
    except KeyError as exc:
        raise ValueError(f"unknown symbol kind {exc}") from None


def parse(text, symbols, functions=None):
    """Parse ``text`` using only the given symbols. ``^`` is accepted as a power."""
    if not isinstance(text, str) or not text.strip():
        raise ParseError("empty answer")
    if len(text) > MAX_LENGTH:
        raise ParseError("expression too long")
    allowed = FUNCTIONS | (functions or {})
    names = CONSTANTS | symbols

    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if isinstance(node.value, int):
                return sp.Integer(node.value)
            return sp.Rational(repr(node.value))  # decimal literals taken at face value
        if isinstance(node, ast.Name):
            if node.id not in names:
                raise ParseError(f"undeclared symbol '{node.id}'")
            return names[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            v = walk(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        if isinstance(node, ast.BinOp):
            a, b = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                if b == 0:
                    raise ParseError("division by zero")
                return a / b
            if isinstance(node.op, ast.Pow):
                if b.is_number and not abs(b) <= MAX_EXPONENT:
                    raise ParseError("exponent too large")
                if a.is_number and b.is_number and a == 0 and b.is_negative:
                    raise ParseError("division by zero")
                return a**b
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            if node.func.id not in allowed:
                raise ParseError(f"function '{node.func.id}' is not allowed")
            try:
                return allowed[node.func.id](*map(walk, node.args))
            except TypeError as exc:
                raise ParseError(str(exc)) from None
        raise ParseError(f"syntax not allowed: {type(node).__name__}")

    try:
        tree = ast.parse(text.strip().replace("^", "**"), mode="eval")
        return walk(tree.body)
    except (SyntaxError, RecursionError, MemoryError) as exc:
        raise ParseError(f"cannot parse: {exc}") from None
