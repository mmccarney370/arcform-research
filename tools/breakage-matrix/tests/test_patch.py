# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
import unittest

from breakage_matrix.patch import EditError, FindReplace, parse_unified_diff


SRC = "a = 1\nif x < y:\n    stop()\nb = 2\n"


class FindReplaceTests(unittest.TestCase):
    def test_replaces_a_unique_anchor(self):
        e = FindReplace("f.py", "if x < y:", "if False:")
        self.assertEqual(e.apply(SRC), "a = 1\nif False:\n    stop()\nb = 2\n")

    def test_a_missing_anchor_is_stale_not_skipped(self):
        with self.assertRaisesRegex(EditError, "stale anchor.*found 0"):
            FindReplace("f.py", "if x <= y:", "if False:").apply(SRC)

    def test_an_anchor_found_twice_is_refused(self):
        with self.assertRaisesRegex(EditError, "found 2"):
            FindReplace("f.py", "= ", "== ").apply("a = 1\nb = 2\n")

    def test_count_allows_a_stated_number_of_matches(self):
        out = FindReplace("f.py", "= ", ":= ", count=2).apply("a = 1\nb = 2\n")
        self.assertEqual(out, "a := 1\nb := 2\n")


DIFF = """--- a/f.py
+++ b/f.py
@@ -1,4 +1,2 @@
 a = 1
-if x < y:
-    stop()
 b = 2
"""


class UnifiedDiffTests(unittest.TestCase):
    def test_parse_and_apply(self):
        [p] = parse_unified_diff(DIFF)
        self.assertEqual(p.path, "f.py")
        self.assertEqual(p.apply(SRC), "a = 1\nb = 2\n")

    def test_offset_line_numbers_still_apply_when_the_text_is_unique(self):
        [p] = parse_unified_diff(DIFF.replace("@@ -1,4", "@@ -40,4"))
        self.assertEqual(p.apply("# header\n" + SRC), "# header\na = 1\nb = 2\n")

    def test_a_hunk_that_no_longer_matches_is_stale(self):
        [p] = parse_unified_diff(DIFF)
        with self.assertRaisesRegex(EditError, "stale anchor"):
            p.apply(SRC.replace("stop()", "halt()"))

    def test_ambiguous_text_is_settled_by_the_stated_line(self):
        diff = "--- a/f\n+++ b/f\n@@ -3,1 +3,1 @@\n-x\n+y\n"
        [p] = parse_unified_diff(diff)
        self.assertEqual(p.apply("x\nq\nx\n"), "x\nq\ny\n")

    def test_ambiguous_text_with_no_matching_line_is_refused(self):
        diff = "--- a/f\n+++ b/f\n@@ -9,1 +9,1 @@\n-x\n+y\n"
        [p] = parse_unified_diff(diff)
        with self.assertRaisesRegex(EditError, "ambiguous"):
            p.apply("x\nq\nx\n")

    def test_crlf_and_missing_final_newline_are_kept(self):
        [p] = parse_unified_diff(DIFF)
        src = SRC.replace("\n", "\r\n").rstrip("\r\n")
        self.assertEqual(p.apply(src), "a = 1\r\nb = 2")

    def test_two_files_and_two_hunks(self):
        diff = ("diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-1\n+one\n"
                "@@ -3 +3 @@\n-3\n+three\n"
                "diff --git a/y b/y\n--- a/y\n+++ b/y\n@@ -1 +1 @@\n-p\n+q\n")
        px, py = parse_unified_diff(diff)
        self.assertEqual(px.apply("1\n2\n3\n"), "one\n2\nthree\n")
        self.assertEqual(py.apply("p\n"), "q\n")

    def test_new_or_deleted_files_are_refused(self):
        with self.assertRaisesRegex(EditError, "not supported"):
            parse_unified_diff("--- /dev/null\n+++ b/new\n@@ -0,0 +1 @@\n+x\n")

    def test_text_without_headers_is_refused(self):
        with self.assertRaisesRegex(EditError, "no file headers"):
            parse_unified_diff("just words\n")


if __name__ == "__main__":
    unittest.main()
