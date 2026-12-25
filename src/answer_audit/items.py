"""Problem items and the answer grader."""
import json
from dataclasses import dataclass, field

import sympy as sp

from .dimensions import DimensionError, infer
from .equivalence import compare, matches_in_limit
from .parsing import ParseError, make_symbols, parse


@dataclass
class Item:
    """One problem. Conventions and limits must be declared by the author, never guessed.

    conventions: [{"name": ..., "sign": true}] or [{"name": ..., "replace": {"J": "J/4"}}]
    limits: [{"symbol": "F", "to": "0"}]
    governing: expression in ``u`` that vanishes when u is the reference, e.g. "diff(u,t)-D*diff(u,x,2)"
    conditions: [{"at": {"x": "0"}, "equals": "0"}]
    """
    id: str
    question: str
    reference: str
    symbols: dict
    dims: dict = field(default_factory=dict)
    answer_dims: dict | None = None
    conventions: list = field(default_factory=list)
    limits: list = field(default_factory=list)
    governing: str | None = None
    conditions: list = field(default_factory=list)

    def __post_init__(self):
        self.table = make_symbols(self.symbols)

    def parse(self, text, **kw):
        return parse(text, self.table, **kw)


@dataclass
class Verdict:
    label: str
    detail: str = ""

    @property
    def correct(self):
        return self.label in ("equivalent", "equivalent_under_convention")


def load_items(path):
    with open(path, encoding="utf-8") as f:
        return {d["id"]: Item(**d) for d in json.load(f)}


def grade(item, answer):
    """Grade one answer. Undecided cases are returned for human review, not marked wrong."""
    reference = item.parse(item.reference)
    try:
        a = item.parse(answer)
    except ParseError as exc:
        return Verdict("unparsed", str(exc))
    c = compare(a, reference)
    if c.equal:
        return Verdict("equivalent", c.method)
    if c.equal is None:
        return Verdict("needs_review", "could not evaluate at enough points")
    for conv in item.conventions:
        alt = reference
        if conv.get("sign"):
            alt = -alt
        if "replace" in conv:
            alt = alt.subs({item.table[k]: item.parse(v) for k, v in conv["replace"].items()},
                           simultaneous=True)
        if compare(a, alt).equal:
            return Verdict("equivalent_under_convention", conv["name"])
    if item.answer_dims is not None and a != 0:
        want = {k: sp.nsimplify(v) for k, v in item.answer_dims.items() if v}
        try:
            got = infer(a, item.dims)
        except DimensionError as exc:
            return Verdict("dimensionally_inconsistent", str(exc))
        if got != want:
            return Verdict("dimensionally_inconsistent", f"got {got}, expected {want}")
    for lim in item.limits:
        if matches_in_limit(a, reference, item.table[lim["symbol"]], lim["to"]):
            return Verdict("limit_only", f"agrees only as {lim['symbol']} -> {lim['to']}")
    return Verdict("not_equivalent", f"differs at {c.witness}")
