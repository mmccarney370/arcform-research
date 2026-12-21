# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Arcform LLC
import os
import shutil
import sys
import tempfile
import unittest

from breakage_matrix import OUTCOME_CAUGHT, OUTCOME_ERRORED, OUTCOME_MISSED
from breakage_matrix.manifest import parse
from breakage_matrix.runner import (JOURNAL_NAME, RunResult, Workspace, check_anchors, classify,
                                    restore_from_journal, run_matrix)

# The "suite" of the tiny project: it fails when the guard is off and says it ran.
SUITE = ("import sys, mod; print('ran 1 test'); "
         "sys.exit(0 if mod.GUARD and mod.LIMIT == 3 else 1)")
SOURCE = "GUARD = True\nLIMIT = 3\nUNTESTED = 'x'\n"


class Project:
    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix="bm-test-")
        with open(os.path.join(self.dir, "mod.py"), "w") as f:
            f.write(SOURCE)

    def manifest(self, *rows, **project):
        p = {"test_command": [sys.executable, "-B", "-c", SUITE], "ran_pattern": "ran [0-9]+ test",
             "error_patterns": ["SyntaxError"], "timeout": 30}
        p.update(project)
        d = {"project": p, "sabotage": list(rows)}
        return parse(d, os.path.join(self.dir, "manifest.json"))

    def text(self):
        with open(os.path.join(self.dir, "mod.py")) as f:
            return f.read()

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def row(id, find, replace, **kw):
    r = {"id": id, "defect": "D", "description": id, "file": "mod.py", "find": find,
         "replace": replace}
    r.update(kw)
    return r


class ClassifyTests(unittest.TestCase):
    def test_table(self):
        cases = [
            (RunResult(1, 0.1, "ran 1 test"), "fail", OUTCOME_CAUGHT),
            (RunResult(0, 0.1, "ran 1 test"), "fail", OUTCOME_MISSED),
            (RunResult(0, 0.1, "ran 1 test"), "pass", OUTCOME_CAUGHT),
            (RunResult(1, 0.1, "ran 1 test"), "pass", OUTCOME_MISSED),
            (RunResult(1, 0.1, "SyntaxError: bad"), "fail", OUTCOME_ERRORED),
            (RunResult(1, 0.1, "collected nothing"), "fail", OUTCOME_ERRORED),
            (RunResult(None, 9.0, "", timed_out=True), "fail", OUTCOME_ERRORED),
            (RunResult(None, 0.0, "", launch_error="no such file"), "fail", OUTCOME_ERRORED),
        ]
        for run, expect, want in cases:
            with self.subTest(run=run, expect=expect):
                got, _ = classify(run, expect, "ran [0-9]+ test", ["SyntaxError"])
                self.assertEqual(got, want)


class MatrixTests(unittest.TestCase):
    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.close()

    def test_caught_missed_and_errored_rows(self):
        m = self.p.manifest(
            row("guard-off", "GUARD = True", "GUARD = False"),
            row("untested", "UNTESTED = 'x'", "UNTESTED = 'y'"),
            row("stale", "GUARD = Maybe", "GUARD = False"),
            row("syntax", "LIMIT = 3", "LIMIT = = 3"),
            row("control", "UNTESTED = 'x'", "UNTESTED = 'z'", expect="pass"),
        )
        r = run_matrix(m)
        self.assertIsNone(r.aborted)
        self.assertTrue(r.baseline and r.baseline[0].passed)
        got = {x.id: x.outcome for x in r.rows}
        self.assertEqual(got, {"guard-off": OUTCOME_CAUGHT, "untested": OUTCOME_MISSED,
                               "stale": OUTCOME_ERRORED, "syntax": OUTCOME_ERRORED,
                               "control": OUTCOME_CAUGHT})
        self.assertIn("stale anchor", [x for x in r.rows if x.id == "stale"][0].detail)
        self.assertEqual(self.p.text(), SOURCE)  # copy mode never writes the tree

    def test_a_failing_baseline_stops_the_run(self):
        m = self.p.manifest(row("guard-off", "GUARD = True", "GUARD = False"),
                            test_command=[sys.executable, "-c", "print('ran 1 test'); raise SystemExit(1)"])
        r = run_matrix(m)
        self.assertIn("baseline failed", r.aborted)
        self.assertEqual(r.rows, [])

    def test_a_timeout_is_errored_not_caught(self):
        m = self.p.manifest(row("guard-off", "GUARD = True", "GUARD = False",
                                test_command=[sys.executable, "-c", "import time; time.sleep(5)"],
                                timeout=0.5))
        r = run_matrix(m, baseline=False)
        self.assertEqual(r.rows[0].outcome, OUTCOME_ERRORED)
        self.assertIn("timed out", r.rows[0].detail)

    def test_in_place_mode_restores_and_removes_its_journal(self):
        m = self.p.manifest(row("guard-off", "GUARD = True", "GUARD = False"),
                            row("limit", "LIMIT = 3", "LIMIT = 4"))
        r = run_matrix(m, mode="inplace")
        self.assertEqual([x.outcome for x in r.rows], [OUTCOME_CAUGHT, OUTCOME_CAUGHT])
        self.assertEqual(self.p.text(), SOURCE)
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, JOURNAL_NAME)))

    def test_only_selects_rows_by_id_or_defect(self):
        m = self.p.manifest(row("a", "GUARD = True", "GUARD = False"),
                            row("b", "LIMIT = 3", "LIMIT = 4", defect="OTHER"))
        self.assertEqual([x.id for x in run_matrix(m, only=["OTHER"]).rows], ["b"])

    def test_check_anchors_runs_nothing_and_names_stale_rows(self):
        m = self.p.manifest(row("ok", "GUARD = True", "GUARD = False"),
                            row("stale", "GUARD = Maybe", "GUARD = False"))
        problems = check_anchors(m)
        self.assertEqual(len(problems), 1)
        self.assertTrue(problems[0].startswith("stale:"))


class RestoreTests(unittest.TestCase):
    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.close()

    def test_restored_file_is_newer_than_the_sabotaged_write(self):
        m = self.p.manifest(row("guard-off", "GUARD = True", "GUARD = False"))
        path = os.path.join(self.p.dir, "mod.py")
        with Workspace(self.p.dir, "inplace") as ws:
            ws.apply(m.sabotages[0])
            sabotaged = os.stat(path).st_mtime_ns
            self.assertIn("GUARD = False", self.p.text())
            ws.restore()
            self.assertGreater(os.stat(path).st_mtime_ns, sabotaged)
        self.assertEqual(self.p.text(), SOURCE)

    def test_journal_recovers_after_a_hard_kill(self):
        m = self.p.manifest(row("guard-off", "GUARD = True", "GUARD = False"))
        ws = Workspace(self.p.dir, "inplace")
        ws.__enter__()
        ws.apply(m.sabotages[0])
        ws._saved.clear()          # simulate a kill: the process forgets everything
        ws.__exit__(None, None, None)
        journal = os.path.join(self.p.dir, JOURNAL_NAME)
        self.assertIn("GUARD = False", self.p.text())
        self.assertTrue(os.path.exists(journal))
        with self.assertRaisesRegex(RuntimeError, "interrupted run"):
            Workspace(self.p.dir, "inplace").__enter__()
        self.assertEqual(restore_from_journal(journal), ["mod.py"])
        self.assertEqual(self.p.text(), SOURCE)
        self.assertFalse(os.path.exists(journal))

    def test_sigterm_during_an_in_place_run_restores_the_file(self):
        import json, signal, subprocess, time
        manifest = os.path.join(self.p.dir, "slow.json")
        with open(manifest, "w") as f:
            json.dump({"project": {"test_command": [sys.executable, "-c",
                                                    "import time; time.sleep(30)"]},
                       "sabotage": [row("guard-off", "GUARD = True", "GUARD = False")]}, f)
        pkg_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        env = dict(os.environ, PYTHONPATH=pkg_root)
        proc = subprocess.Popen([sys.executable, "-B", "-m", "breakage_matrix", "run", manifest,
                                 "--inplace", "--no-baseline", "--quiet"], env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + 20
        while "GUARD = False" not in self.p.text() and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertIn("GUARD = False", self.p.text())
        proc.send_signal(signal.SIGTERM)
        proc.wait(timeout=20)
        self.assertEqual(self.p.text(), SOURCE)
        self.assertFalse(os.path.exists(os.path.join(self.p.dir, JOURNAL_NAME)))

    def test_a_failing_edit_leaves_nothing_changed(self):
        rows = [{"id": "two", "defect": "D", "description": "d", "edits": [
            {"file": "mod.py", "find": "GUARD = True", "replace": "GUARD = False"},
            {"file": "mod.py", "find": "NOT THERE", "replace": "x"}]}]
        m = self.p.manifest(*rows)
        r = run_matrix(m, mode="inplace", baseline=False)
        self.assertEqual(r.rows[0].outcome, OUTCOME_ERRORED)
        self.assertEqual(self.p.text(), SOURCE)


if __name__ == "__main__":
    unittest.main()


class ContainmentTests(unittest.TestCase):
    """A row must never write outside the project root, even through a link."""

    def setUp(self):
        self.p = Project()
        self.outside = tempfile.mkdtemp(prefix="bm-outside-")
        self.victim = os.path.join(self.outside, "victim.py")
        with open(self.victim, "w") as f:
            f.write("GUARD = True\n")
        os.symlink(self.victim, os.path.join(self.p.dir, "link.py"))

    def tearDown(self):
        self.p.close()
        shutil.rmtree(self.outside, ignore_errors=True)

    def victim_text(self):
        with open(self.victim) as f:
            return f.read()

    def test_a_row_through_a_link_out_of_the_root_is_refused_in_both_modes(self):
        for mode in ("copy", "inplace"):
            with self.subTest(mode=mode):
                m = self.p.manifest(row("escape", "GUARD = True", "GUARD = False", file="link.py"))
                r = run_matrix(m, mode=mode, baseline=False)
                self.assertEqual(r.rows[0].outcome, OUTCOME_ERRORED)
                self.assertIn("outside the root", r.rows[0].detail)
                self.assertEqual(self.victim_text(), "GUARD = True\n")
                self.assertEqual(self.p.text(), SOURCE)

    def test_check_anchors_refuses_a_link_out_of_the_root(self):
        m = self.p.manifest(row("escape", "GUARD = True", "GUARD = False", file="link.py"))
        problems = check_anchors(m)
        self.assertEqual(len(problems), 1)
        self.assertIn("outside the root", problems[0])

    def test_a_journal_naming_a_path_outside_its_root_writes_nothing(self):
        import hashlib
        import json
        raw = b"owned\n"
        entry = {"hex": raw.hex(), "sha256": hashlib.sha256(raw).hexdigest()}
        journal = os.path.join(self.p.dir, JOURNAL_NAME)
        for rel in ("../" + os.path.basename(self.outside) + "/victim.py", "link.py"):
            with self.subTest(rel=rel):
                with open(journal, "w") as f:
                    json.dump({"root": self.p.dir, "files": {"mod.py": entry, rel: entry}}, f)
                with self.assertRaisesRegex(RuntimeError, "refused"):
                    restore_from_journal(journal)
                self.assertEqual(self.victim_text(), "GUARD = True\n")
                self.assertEqual(self.p.text(), SOURCE)  # nothing written before the refusal
