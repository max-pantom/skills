#!/usr/bin/env python3
"""wc2: count lines, words and characters of files or stdin."""
import json
import sys


def count(text):
    return text.count("\n"), len(text.split()), len(text)


def main(argv):
    as_json = "--json" in argv
    paths = [a for a in argv if a != "--json"]
    status = 0
    if paths:
        for path in paths:
            try:
                with open(path, encoding="utf-8", newline="") as f:
                    lines, words, chars = count(f.read())
            except (OSError, UnicodeDecodeError) as e:
                reason = e.strerror if isinstance(e, OSError) and e.strerror else str(e)
                print(f"wc2: {path}: {reason}", file=sys.stderr)
                status = 1
                continue
            if as_json:
                print(json.dumps({"lines": lines, "words": words, "chars": chars, "file": path}))
            else:
                print(f"{lines} {words} {chars} {path}")
    else:
        text = sys.stdin.buffer.read().decode("utf-8")
        lines, words, chars = count(text)
        if as_json:
            print(json.dumps({"lines": lines, "words": words, "chars": chars}))
        else:
            print(f"{lines} {words} {chars}")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
