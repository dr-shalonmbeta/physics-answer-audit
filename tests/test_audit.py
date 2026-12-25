import json
from pathlib import Path

import pytest
import sympy as sp

import answer_audit as aa
from answer_audit.derivation import summarise
from answer_audit.dimensions import DimensionError, infer
from answer_audit.parsing import make_symbols

DATA = Path(__file__).parents[1] / "data"
ITEMS = aa.load_items(DATA / "items.json")
RESPONSES = [json.loads(s) for s in (DATA / "responses.jsonl").read_text().splitlines()]
X = make_symbols({"x": "real", "a": "positive", "n": "integer"})


@pytest.mark.parametrize("i", range(len(RESPONSES)))
def test_labelled_responses(i):
    row = summarise(ITEMS, [RESPONSES[i]])["rows"][0]
    assert row["verdict"] == RESPONSES[i]["expect"], row


def test_only_the_planted_reference_fails():
    assert [k for k, v in ITEMS.items() if aa.audit_reference(v)] == ["broken_reference"]


@pytest.mark.parametrize("text", [
    "__import__('os').system('true')", "x.__class__", "open('f')", "[1]", "lambda: 1",
    "9**9**9", "y", "", "x if x else 1", "1/0", "0^(-1)", "sin(x, x, x)"])
def test_unsafe_or_invalid_text_is_rejected(text):
    with pytest.raises(aa.ParseError):
        aa.parse(text, X)


@pytest.mark.parametrize("a, b, equal", [
    ("a/(3*sqrt(6))", "sqrt(6)*a/18", True),
    ("sin(x)^2+cos(x)^2", "1", True),
    ("cos(2*n*pi)", "1", True),
    ("sqrt(x^2)", "x", False),            # differs for negative x
    ("sqrt(a^2)", "a", True),
    ("exp(x)", "1+x+x^2/2", False),
    ("0.5*x", "x/2", True),
    ("a*1.0000000001", "a", False)])
def test_equivalence(a, b, equal):
    assert aa.compare(aa.parse(a, X), aa.parse(b, X)).equal is equal


def test_inequality_has_a_valid_witness():
    c = aa.compare(X["x"], X["x"] ** 2)
    v = sp.Rational(c.witness["x"])
    assert v != v**2


def test_dimensions():
    d = {"x": {"L": 1}, "a": {"L": 1}}
    assert infer(X["x"] ** 2 / X["a"], d) == {"L": 1}
    with pytest.raises(DimensionError):
        infer(X["x"] + 1, d)
    with pytest.raises(DimensionError):
        infer(sp.sin(X["x"]), d)


def test_zero_reference_is_flagged():
    item = aa.Item("z", "", "x-x", {"x": "real"})
    assert "identically zero" in aa.audit_reference(item)[0]


def test_derivation_reports_first_bad_step():
    item = aa.Item("d", "", "a^2", {"a": "positive"})
    r = aa.audit_derivation(item, [{"expr": "a*a"}, {"expr": "2*a"}, {"expr": "a^2"}], "a^2")
    assert (r.status, r.step) == ("broken", 1)
    assert aa.audit_derivation(item, [{"expr": "a*a"}], "a^2").status == "sound"
    assert aa.audit_derivation(item, [], "a^2").status == "not_supplied"
    assert aa.audit_derivation(item, [{"expr": "a*a"}], "a^3").status == "broken"


def test_correct_answers_with_bad_derivations_lower_adjusted_accuracy():
    s = summarise(ITEMS, RESPONSES)
    assert s["string_match_accuracy"] < s["accuracy"]
    assert s["derivation_adjusted_accuracy"] < s["accuracy"]
