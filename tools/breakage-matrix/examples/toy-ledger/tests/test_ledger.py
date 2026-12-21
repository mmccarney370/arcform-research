# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""The toy ledger's tests, as they stood after the fixes.

They have a gap on purpose: no test spends a sender's whole balance, so a
sabotage that refuses an exact-balance transfer is not caught. The matrix in
manifest.toml shows it as MISSED.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ledger import total, transfer  # noqa: E402


class TransferTests(unittest.TestCase):
    def test_a_transfer_moves_the_amount_and_conserves(self):
        before = {"a": 10, "b": 0}
        after = transfer(before, "a", "b", 4)
        self.assertEqual(after, {"a": 6, "b": 4})
        self.assertEqual(total(after), total(before))

    def test_toy1_an_overspend_is_refused(self):
        with self.assertRaisesRegex(ValueError, "insufficient funds"):
            transfer({"a": 3, "b": 0}, "a", "b", 4)

    def test_toy2_a_transfer_to_oneself_conserves(self):
        before = {"a": 10}
        self.assertEqual(transfer(before, "a", "a", 7), before)

    def test_a_zero_amount_is_refused(self):
        with self.assertRaisesRegex(ValueError, "positive"):
            transfer({"a": 3}, "a", "b", 0)


if __name__ == "__main__":
    unittest.main()
