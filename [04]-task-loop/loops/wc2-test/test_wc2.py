import json
import subprocess
import sys
from pathlib import Path

import wc2

HERE = Path(__file__).parent


def run(*args, stdin=""):
    return subprocess.run([sys.executable, str(HERE / "wc2.py"), *args],
                          input=stdin, capture_output=True, text=True)


def test_count_basic():
    assert wc2.count("a b\nc\n") == (2, 3, 6)


def test_count_empty():
    assert wc2.count("") == (0, 0, 0)


def test_sample_file():
    r = run(str(HERE / "sample.txt"))
    assert r.returncode == 0
    assert r.stdout.split()[:3] == ["3", "9", "44"]


def test_stdin_plain():
    assert run(stdin="a b\n").stdout == "1 2 4\n"


def test_stdin_json():
    r = run("--json", stdin="a b\n")
    assert json.loads(r.stdout) == {"lines": 1, "words": 2, "chars": 4}


def test_file_json_has_file_key(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hi there\n")
    d = json.loads(run("--json", str(p)).stdout)
    assert d["file"] == str(p) and d["words"] == 2


def test_missing_file():
    r = run("nope-does-not-exist.txt")
    assert r.returncode == 1
    assert "nope-does-not-exist.txt" in r.stderr
    assert r.stdout == ""
