# wc2: a small Python word-count CLI
## Outcome
`wc2.py` counts lines, words, and characters of files or stdin, like `wc`, plus a `--json` flag. It has pytest tests and a README.
## Acceptance criteria
| # | Criterion | Check type | check.sh name |
|---|---|---|---|
| A1 | `python wc2.py sample.txt` prints `<lines> <words> <chars> sample.txt` (for the sample: `3 9 44 sample.txt`, verified with real `wc`) | command | plain |
| A2 | `echo "a b" \| python wc2.py --json` prints `{"lines": 1, "words": 2, "chars": 4}` | command | json-stdin |
| A3 | a missing file prints an error to stderr and exits 1 | command | missing-file |
| A4 | `pytest -q` passes with at least 5 tests | command | tests |
| A5 | README explains usage with examples for files, stdin and --json | judge | readme |
## Constraints
- Python 3 standard library only (pytest for tests). Single file `wc2.py`. Do not modify sample.txt. Use `.venv/bin/python` to run things.
## Out of scope
- packaging, setup.py, CI
## Budget
max iterations: 8 | stall: 3 | timeout: 600s
