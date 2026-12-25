"""Command line: python -m answer_audit data/items.json data/responses.jsonl [--json]"""
import argparse
import json

from .derivation import summarise
from .items import load_items


def main(argv=None):
    p = argparse.ArgumentParser(prog="answer_audit", description=__doc__)
    p.add_argument("items")
    p.add_argument("responses")
    p.add_argument("--json", action="store_true", help="print the full report as JSON")
    a = p.parse_args(argv)
    with open(a.responses, encoding="utf-8") as f:
        responses = [json.loads(line) for line in f if line.strip()]
    s = summarise(load_items(a.items), responses)
    if a.json:
        print(json.dumps(s, indent=2))
        return
    print(f"{'item':24s}{'string':>8s}  {'verdict':30s}derivation")
    for r in s["rows"]:
        m = {True: "ok", False: "wrong"}.get(r.get("string_match"), "-")
        print(f"{r['item']:24s}{m:>8s}  {r['verdict']:30s}{r.get('derivation', '-')}")
    for k, problems in s["bad_references"].items():
        print(f"\nreference problem in {k}: {'; '.join(problems)}")
    print(f"\nscored responses              {s['scored']}")
    print(f"string-match accuracy         {s['string_match_accuracy']:.0%}")
    print(f"equivalence accuracy          {s['accuracy']:.0%}")
    print(f"derivation-adjusted accuracy  {s['derivation_adjusted_accuracy']:.0%}")


if __name__ == "__main__":
    main()
