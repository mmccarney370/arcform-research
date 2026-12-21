# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""breakage-matrix: prove that each fix is guarded.

For every fix, a manifest lists sabotages: edits that put the old defect (or a
plausible variant of it) back into the code. The runner applies each sabotage
on its own, runs the test command, restores the code, and records whether the
tests caught it. The result is a matrix in Markdown and JSON, and a non-zero
exit status if any sabotage was missed.

Standard library only. See README.md for the manifest format.
"""

__version__ = "1.0.0"

OUTCOME_CAUGHT = "caught"
OUTCOME_MISSED = "missed"
OUTCOME_ERRORED = "errored"

EXIT_ALL_CAUGHT = 0
EXIT_MISSED = 1
EXIT_ERRORED = 2
EXIT_BASELINE_OR_USAGE = 3
