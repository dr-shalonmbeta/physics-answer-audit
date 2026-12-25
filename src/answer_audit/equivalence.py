"""Decide whether two expressions are the same function on a declared domain."""
import random
from dataclasses import dataclass, field

import sympy as sp

POINTS, DIGITS, TOL = 16, 40, sp.Float("1e-25")


@dataclass
class Comparison:
    equal: bool | None          # None means undecided
    method: str                 # "symbolic", "numeric" or "undecided"
    witness: dict = field(default_factory=dict)  # a point where the two differ


def _point(symbols, rng):
    p = {}
    for s in symbols:
        if s.is_integer:
            p[s] = sp.Integer(rng.randint(1, 6))
        else:
            v = sp.Rational(rng.randint(200, 3000), 1009)
            p[s] = v if s.is_positive or rng.random() < 0.5 else -v
    return p


def _value(expr, point):
    v = sp.N(expr.subs(point), DIGITS)
    return v if v.is_number and v.is_finite else None


def compare(a, b, seed=0):
    """Compare numerically at random high-precision points, then try to prove equality.

    Inequality comes with a witness point. "numeric" equality is strong evidence, not proof.
    """
    if a == b:
        return Comparison(True, "symbolic")
    symbols = sorted(a.free_symbols | b.free_symbols, key=str)
    rng, valid = random.Random(seed), 0
    for _ in range(4 * POINTS):
        p = _point(symbols, rng)
        x, y = _value(a, p), _value(b, p)
        if x is None or y is None:
            continue
        valid += 1
        size = max(abs(x), abs(y))
        if size > sp.Float("1e-30") and abs(x - y) > TOL * size:
            return Comparison(False, "numeric", {str(k): str(v) for k, v in p.items()})
        if valid == POINTS or not symbols:
            break
    if valid < (POINTS // 2 if symbols else 1):
        return Comparison(None, "undecided")
    proved = sp.simplify(a - b) == 0
    return Comparison(True, "symbolic" if proved else "numeric")


def matches_in_limit(a, b, symbol, to, seed=0):
    """True if a/b tends to one as ``symbol`` tends to '0' or 'oo'.

    Checked numerically: the deviation must be small and shrink as the limit is approached.
    """
    others = sorted((a.free_symbols | b.free_symbols) - {symbol}, key=str)
    rng = random.Random(seed)
    for _ in range(3):
        point, deviations = _point(others, rng), []
        for power in (4, 8):
            value = sp.Integer(10) ** (power if to == "oo" else -power)
            x, y = (_value(e, point | {symbol: value}) for e in (a, b))
            if x is None or y is None or y == 0:
                return False
            deviations.append(abs(x / y - 1))
        if deviations[1] > sp.Float("1e-6") or deviations[1] > deviations[0]:
            return False
    return True
