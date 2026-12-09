# wc2

A small Python word-count CLI, like `wc`, with an optional `--json` flag.
It prints the number of lines, words, and characters. Python 3 standard library only.

## Usage

```
python wc2.py [--json] [FILE ...]
```

With no files, wc2 reads from stdin.

### Files

```
$ python wc2.py sample.txt
3 9 44 sample.txt
```

Output is `<lines> <words> <chars> <file>`, matching `wc -l -w -m`.

### Stdin

```
$ echo "a b" | python wc2.py
1 2 4
```

### JSON output

```
$ echo "a b" | python wc2.py --json
{"lines": 1, "words": 2, "chars": 4}

$ python wc2.py --json sample.txt
{"lines": 3, "words": 9, "chars": 44, "file": "sample.txt"}
```

When counting a file, the JSON includes a `"file"` key.

## Errors

A missing or unreadable file prints `wc2: <path>: <reason>` to stderr,
processing continues with the remaining files, and the exit code is 1.

```
$ python wc2.py nope.txt
wc2: nope.txt: No such file or directory
```

## Tests

```
python -m pytest -q
```
