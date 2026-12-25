"""Audit a derivation given as a chain of expressions that should all be equal.

Each step is {"expr": "...", "by": "..."}. Steps tagged with a shortcut method are reported,
because a right final answer does not show that the reasoning was valid. Tags are supplied by
an annotator: this module cannot detect a shortcut that nobody has declared.
"""
from dataclasses import dataclass

from .equivalence import compare
from .items import grade
from .parsing import ParseError

SHORTCUTS = {"numerical_search", "enumeration", "pattern_guess", "formula_guess", "answer_guess"}


@dataclass
class DerivationReport:
    status: str               # sound | broken | shortcut | not_supplied | needs_review
    step: int | None = None   # index of the first offending step
    detail: str = ""


def audit_derivation(item, steps, answer):
    if not steps:
        return DerivationReport("not_supplied")
    previous = None
    for i, s in enumerate(steps):
        if s.get("by") in SHORTCUTS:
            return DerivationReport("shortcut", i, s["by"])
        try:
            expr = item.parse(s["expr"])
        except ParseError as exc:
            return DerivationReport("needs_review", i, str(exc))
        if previous is not None:
            c = compare(previous, expr)
            if c.equal is None:
                return DerivationReport("needs_review", i, "undecided step")
            if not c.equal:
                return DerivationReport("broken", i, f"differs from previous step at {c.witness}")
        previous = expr
    try:
        final = compare(previous, item.parse(answer)).equal
    except ParseError as exc:
        return DerivationReport("needs_review", len(steps), str(exc))
    if not final:
        return DerivationReport("broken", len(steps), "stated answer is not the last step")
    return DerivationReport("sound")


def summarise(items, responses):
    """Raw, string-match and derivation-adjusted accuracy, with one row per response.

    Responses whose reference fails its own audit are excluded from every accuracy.
    """
    from .reference import audit_reference
    bad = {k: p for k, v in items.items() if (p := audit_reference(v))}
    rows = []
    for r in responses:
        item = items[r["item"]]
        row = {"item": r["item"], "answer": r["answer"]}
        if r["item"] in bad:
            row |= {"verdict": "bad_reference", "detail": "; ".join(bad[r["item"]])}
        else:
            v = grade(item, r["answer"])
            d = audit_derivation(item, r.get("steps"), r["answer"])
            row |= {"verdict": v.label, "detail": v.detail, "correct": v.correct,
                    "derivation": d.status, "derivation_detail": d.detail,
                    "string_match": "".join(r["answer"].split()) == "".join(item.reference.split())}
        rows.append(row)
    scored = [r for r in rows if "correct" in r]
    n = len(scored) or 1
    return {"rows": rows, "bad_references": bad, "scored": len(scored),
            "string_match_accuracy": sum(r["string_match"] for r in scored) / n,
            "accuracy": sum(r["correct"] for r in scored) / n,
            "derivation_adjusted_accuracy":
                sum(r["correct"] and r["derivation"] == "sound" for r in scored) / n}
