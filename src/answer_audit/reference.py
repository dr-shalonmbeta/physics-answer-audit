"""Check the reference answer itself before anyone is graded against it."""
import sympy as sp

from .dimensions import DimensionError, infer
from .equivalence import compare
from .parsing import ParseError


def audit_reference(item):
    """Return a list of problems found in the item's reference answer; empty if none."""
    try:
        ref = item.parse(item.reference)
    except ParseError as exc:
        return [f"reference does not parse: {exc}"]
    problems = []
    if compare(ref, sp.Integer(0)).equal:
        problems.append("reference is identically zero")
    if item.answer_dims is not None and not problems:
        want = {k: sp.nsimplify(v) for k, v in item.answer_dims.items() if v}
        try:
            got = infer(ref, item.dims)
            if got != want:
                problems.append(f"reference has dimensions {got}, expected {want}")
        except DimensionError as exc:
            problems.append(f"reference is dimensionally inconsistent: {exc}")
    if item.governing:
        item_table = item.table | {"u": ref}
        from .parsing import parse
        residual = parse(item.governing, item_table, functions={"diff": sp.diff})
        if not compare(residual, sp.Integer(0)).equal:
            problems.append("reference does not satisfy the governing equation")
    for cond in item.conditions:
        at = {item.table[k]: item.parse(v) for k, v in cond["at"].items()}
        value, target = ref.subs(at, simultaneous=True), item.parse(cond["equals"])
        if not compare(sp.simplify(value), target).equal:
            problems.append(f"condition at {cond['at']} fails: expected {cond['equals']}")
    return problems
