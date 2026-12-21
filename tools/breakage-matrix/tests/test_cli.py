# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""End-to-end: the toy-ledger example behaves as its manifest says."""
import contextlib
import io
import json
import os
import tempfile
import unittest

from breakage_matrix import EXIT_ALL_CAUGHT, EXIT_BASELINE_OR_USAGE, EXIT_MISSED
from breakage_matrix.cli import main

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLE = os.path.join(HERE, "..", "examples", "toy-ledger", "manifest.toml")
LEDGER = os.path.join(HERE, "..", "examples", "toy-ledger", "ledger.py")


def quiet(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = main(argv)
    return code, out.getvalue()


class ExampleTests(unittest.TestCase):
    def test_the_example_catches_two_and_misses_one(self):
        with open(LEDGER, "rb") as f:
            before = f.read()
        with tempfile.TemporaryDirectory() as d:
            md, js = os.path.join(d, "m.md"), os.path.join(d, "m.json")
            code, out = quiet(["run", EXAMPLE, "--md", md, "--json", js, "--quiet"])
            self.assertEqual(code, EXIT_MISSED)
            self.assertIn("GAPS: 1 missed; 2 of 3 caught", out)
            with open(js) as f:
                result = json.load(f)
            outcomes = {r["id"]: r["outcome"] for r in result["rows"]}
            self.assertEqual(outcomes, {"TOY-1-a": "caught", "TOY-1-b": "missed",
                                        "TOY-2-a": "caught"})
            self.assertEqual(result["summary"], {"caught": 2, "missed": 1, "errored": 0, "total": 3})
            with open(md) as f:
                self.assertIn("**MISSED**", f.read())
        with open(LEDGER, "rb") as f:
            self.assertEqual(f.read(), before)

    def test_only_the_caught_rows_exit_zero(self):
        code, _ = quiet(["run", EXAMPLE, "--only", "TOY-1-a", "TOY-2-a", "--quiet"])
        self.assertEqual(code, EXIT_ALL_CAUGHT)

    def test_check_finds_no_stale_anchor(self):
        code, out = quiet(["check", EXAMPLE])
        self.assertEqual(code, 0)
        self.assertIn("3 rows checked, 0 stale", out)

    def test_a_bad_manifest_path_is_a_usage_error(self):
        code, _ = quiet(["run", "does-not-exist.toml"])
        self.assertEqual(code, EXIT_BASELINE_OR_USAGE)


if __name__ == "__main__":
    unittest.main()
