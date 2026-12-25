"""Dimensional analysis over exponent dictionaries such as {"L": 2, "T": -1}."""
import sympy as sp


class DimensionError(ValueError):
    """The expression combines quantities with incompatible dimensions."""


def _clean(d):
    return {k: sp.nsimplify(v) for k, v in d.items() if v != 0}


def infer(expr, dims):
    """Return the dimensions of ``expr``. ``dims`` maps symbol names to exponent dictionaries."""
    if expr.is_number:
        return {}
    if expr.is_Symbol:
        return _clean(dims.get(expr.name, {}))
    if expr.is_Add:
        parts = [infer(a, dims) for a in expr.args]
        if any(p != parts[0] for p in parts[1:]):
            raise DimensionError(f"sum of unlike quantities in {expr}")
        return parts[0]
    if expr.is_Mul:
        total = {}
        for a in expr.args:
            for k, v in infer(a, dims).items():
                total[k] = total.get(k, 0) + v
        return _clean(total)
    if expr.is_Pow and not isinstance(expr, sp.exp):
        base, power = expr.as_base_exp()
        if infer(power, dims):
            raise DimensionError(f"exponent {power} is not dimensionless")
        b = infer(base, dims)
        if b and not power.is_number:
            raise DimensionError(f"dimensional base with symbolic exponent in {expr}")
        return _clean({k: v * power for k, v in b.items()})
    if isinstance(expr, sp.Abs):
        return infer(expr.args[0], dims)
    if isinstance(expr, sp.log):
        # log(a) - log(b) may have been expanded from log(a/b); be strict and ask for the ratio.
        pass
    for a in expr.args:
        if infer(a, dims):
            raise DimensionError(f"argument of {expr.func.__name__} is not dimensionless: {a}")
    return {}
