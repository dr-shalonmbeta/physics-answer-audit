# physics-answer-audit

Checks AI answers to mathematical physics problems, the reference answers they are graded against, and the derivations behind them.

## Why

Work from 2026 describes three linked problems:

1. **Graders and references are often at fault.** An expert re-grading of physics benchmarks attributed 194 audited errors to the benchmark, 95 to the grader and 19 to the model. Causes included rejected equivalent forms, unstated conventions and wrong references ([arXiv:2609.13009](https://arxiv.org/abs/2609.13009)).
2. **A right answer can hide an invalid method.** One study found shortcut rates rising from about 2% on easy textbook problems to 37% on Humanity's Last Exam items ([arXiv:2608.02442](https://arxiv.org/abs/2608.02442)).
3. **Failures need diagnosis, not just counting.** December 2026 work examines whether particular reasoning errors recur ([arXiv:2612.36769](https://arxiv.org/abs/2612.36769)).

This is an independent tool, not an implementation of those papers.

## What it does

| Check | Outcome |
|---|---|
| Same function, different form | `equivalent` |
| Differs by a convention the author declared | `equivalent_under_convention` |
| Matches only in a declared limit | `limit_only` |
| Wrong units, or unlike quantities added | `dimensionally_inconsistent` |
| Different function | `not_equivalent`, with a point where they differ |
| Cannot be decided | `needs_review`, never silently marked wrong |
| Reference is zero, has wrong units or fails its own equation | `bad_reference`, excluded from scoring |
| Derivation has a false step or a tagged shortcut | lowers derivation-adjusted accuracy only |

Answers are read by a whitelisted parser. `sympy.sympify` evaluates its input as Python and is not safe for model output.

## Demonstration

```
string-match accuracy         17%
equivalence accuracy          67%
derivation-adjusted accuracy  50%
```

The 13 responses in `data/` are **hand-written to exercise each check**. They are not outputs of any AI model, and these percentages say nothing about any model's ability. Run `python build_data.py` to regenerate them.

## Limits

- Equality marked `numeric` is strong evidence at 16 high-precision points, not a proof.
- Conventions and limits must be declared by the problem author.
- Shortcuts must be tagged by an annotator. The tool cannot find one nobody has marked.
- Closed-form scalar answers only: no operators, tensors or free text.

## Install and run

```bash
python -m pip install -e ".[dev]"
pytest
python -m answer_audit data/items.json data/responses.jsonl
```

## Licence

MIT
