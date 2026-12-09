- wc2.py reads with newline="" so chars match wc -m; lines = count of "
". check.sh runs from wc2-test/ with .venv/bin/python.
- --json with files adds a "file" key; stdin output has exactly lines/words/chars. Missing-file check already passes via traceback (exit 1) but item 3 should give a clean stderr message.
- Missing/unreadable files: wc2 prints "wc2: <path>: <reason>" to stderr, continues, exits 1 at end.
- pytest tests live in test_wc2.py (7 tests); run with .venv/bin/python -m pytest -q from wc2-test/.
- README examples must be real output; verified by running wc2.py against sample.txt. Judge uses claude haiku on README.md.
