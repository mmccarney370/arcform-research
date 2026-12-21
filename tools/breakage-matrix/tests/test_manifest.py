# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
import json
import os
import sys
import tempfile
import unittest

from breakage_matrix.manifest import ManifestError, load, parse
from breakage_matrix.patch import FilePatch, FindReplace


def row(**kw):
    base = {"id": "R1", "defect": "D-1", "description": "guard removed",
            "file": "m.py", "find": "GUARD = True", "replace": "GUARD = False"}
    base.update(kw)
    return base


def data(*rows, **project):
    p = {"test_command": ["{python}", "-c", "pass"]}
    p.update(project)
    return {"project": p, "sabotage": list(rows) or [row()]}


class ParseTests(unittest.TestCase):
    def test_minimal_manifest(self):
        m = parse(data())
        self.assertEqual(len(m.sabotages), 1)
        s = m.sabotages[0]
        self.assertIsInstance(s.edits[0], FindReplace)
        self.assertEqual(s.expect, "fail")
        self.assertEqual(s.test_command[0], sys.executable)

    def test_a_string_command_is_split(self):
        m = parse(data(test_command="{python} -m unittest -q"))
        self.assertEqual(m.test_command, [sys.executable, "-m", "unittest", "-q"])

    def test_patch_rows_and_edit_lists(self):
        diff = "--- a/m.py\n+++ b/m.py\n@@ -1 +1 @@\n-GUARD = True\n+GUARD = False\n"
        r2 = {"id": "R2", "defect": "D-1", "description": "d", "patch": diff}
        r3 = {"id": "R3", "defect": "D-2", "description": "d", "edits": [
            {"file": "a.py", "find": "x", "replace": "y"},
            {"file": "b.py", "find": "p", "replace": "q", "count": 2}]}
        m = parse(data(row(), r2, r3))
        self.assertIsInstance(m.sabotages[1].edits[0], FilePatch)
        self.assertEqual(m.sabotages[2].files, ["a.py", "b.py"])
        self.assertEqual(m.sabotages[2].edits[1].count, 2)

    def test_rejections(self):
        cases = [
            ({"sabotage": [row()]}, "test_command"),
            (data(row(), row()), "duplicate id"),
            (data(row(patch="--- a/x\n+++ b/x\n@@ -1 +1 @@\n-a\n+b\n")), "exactly one"),
            (data(row(colour="red")), "unknown keys"),
            (data(row(file="../outside.py")), "inside the root"),
            (data(row(replace="GUARD = True")), "changes nothing"),
            (data(row(expect="maybe")), "expect"),
            (data(row(id="")), "'id' is required"),
            (data(error_patterns=["("]), "bad regular expression"),
            ({"project": {"test_command": "x"}, "sabotage": []}, "no \\[\\[sabotage\\]\\]"),
        ]
        for d, msg in cases:
            with self.subTest(msg=msg):
                with self.assertRaisesRegex(ManifestError, msg):
                    parse(d)

    def test_row_overrides_and_inherited_patterns(self):
        m = parse(data(row(test_command=["true"], timeout=5, error_patterns=["boom"]),
                       error_patterns=["SyntaxError"], ran_pattern="ran"))
        s = m.sabotages[0]
        self.assertEqual(s.test_command, ["true"])
        self.assertEqual(s.timeout, 5.0)
        self.assertEqual(s.error_patterns, ["SyntaxError", "boom"])
        self.assertEqual(s.ran_pattern, "ran")


class LoadTests(unittest.TestCase):
    def test_json_and_toml_give_the_same_rows(self):
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "m.json")
            with open(j, "w") as f:
                json.dump(data(), f)
            t = os.path.join(d, "m.toml")
            with open(t, "w") as f:
                f.write('[project]\ntest_command = ["{python}", "-c", "pass"]\n\n'
                        '[[sabotage]]\nid = "R1"\ndefect = "D-1"\ndescription = "guard removed"\n'
                        'file = "m.py"\nfind = "GUARD = True"\nreplace = "GUARD = False"\n')
            mj, mt = load(j), load(t)
            self.assertEqual(mj.root, d)
            self.assertEqual(mj.sabotages[0].edits, mt.sabotages[0].edits)

    def test_unknown_extension(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml") as f:
            with self.assertRaisesRegex(ManifestError, "toml or .json"):
                load(f.name)


if __name__ == "__main__":
    unittest.main()
