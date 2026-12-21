<!-- SPDX-License-Identifier: Apache-2.0 -->
# breakage-matrix

A small, standard-library-only reference implementation of **breakage testing**, the method described in paper [AR-2](../../papers/AR-2-breakage-testing/paper.md).

For every fix, a manifest lists *sabotages*: edits that put the old defect, or a plausible variant of it, back into the code. The tool applies each sabotage on its own, runs the test command, restores the code, and records whether the tests caught it. It writes the result as a Markdown and a JSON matrix and exits non-zero if any sabotage was missed. The matrix is meant to be part of a fix's definition of done: a fix is not finished until every row is caught, or until a row that cannot be caught is recorded with the reason.

It is a reference implementation of the method, not a port of the Apeiron project's own scripts. Those are 119 single-file Python scripts specialised for a Rust workspace (see the paper, §4). This tool generalises their harness and adds the safeguards that the project added one incident at a time.

## Contents

| Path | What it is |
|---|---|
| `breakage_matrix/manifest.py` | Reads and validates a TOML or JSON manifest |
| `breakage_matrix/patch.py` | Find/replace edits and a strict unified-diff applier |
| `breakage_matrix/runner.py` | Workspace (copy or journalled in-place), baseline, classification |
| `breakage_matrix/report.py` | Markdown and JSON output |
| `breakage_matrix/cli.py` | The `run`, `check` and `restore` commands |
| `tests/` | Unit and end-to-end tests (`python -m unittest`) |
| `examples/toy-ledger/` | A buggy-then-fixed function, its tests and a manifest with one missed row |

## Requirements

Python 3.9 or later, nothing else. TOML manifests need Python 3.11 or later (`tomllib`); JSON manifests work on 3.9 and 3.10.

## Quick start

No installation is needed. From this directory:

```sh
python -m unittest discover -s tests -t .           # the tool's own tests
python -m breakage_matrix check examples/toy-ledger/manifest.toml
python -m breakage_matrix run examples/toy-ledger/manifest.toml --md matrix.md --json matrix.json
```

Or install it (`pip install .`) and use the `breakage-matrix` command.

The example prints, in part:

```text
TOY-1-a: the overspend check is removed (as before the fix)
  -> CAUGHT (tests failed (exit 1))
TOY-1-b: variant: the check refuses a transfer of the whole balance (off by one)
  -> MISSED (tests passed with the sabotage in place)
TOY-2-a: the self-transfer guard is removed and the credit is read from the old map (as before the fix)
  -> CAUGHT (tests failed (exit 1))
GAPS: 1 missed; 2 of 3 caught
```

and exits with status 1. Row `TOY-1-b` is missed on purpose: no test spends a sender's whole balance, so an off-by-one in the guard goes unseen. Adding that test turns the row to caught. The manifest also records, as a comment, a candidate row that is *not* in the matrix because it is an equivalent mutant (it survives because the code after the guard already conserves money), with the reason. Both are the patterns the paper describes.

## Manifest format

```toml
[project]
name = "toy-ledger"
root = "."                          # relative to the manifest file
test_command = ["{python}", "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."]
timeout = 60                        # seconds per test run
ran_pattern = "Ran [1-9][0-9]* tests?"   # a run counts only if this appears
error_patterns = ["SyntaxError", "ModuleNotFoundError"]  # these mean "did not run"
copy_ignore = ["target", "node_modules"] # not copied in copy mode
env = { RUST_BACKTRACE = "0" }      # extra environment for the test command

[[sabotage]]
id = "TOY-1-a"                      # unique row id
defect = "TOY-1"                    # the defect (incident) this row guards
description = "the overspend check is removed (as before the fix)"
file = "ledger.py"
find = "    if balances.get(sender, 0) < amount:\n        raise ValueError(\"insufficient funds\")\n"
replace = ""
count = 1                           # the anchor must occur exactly this often (default 1)

[[sabotage]]
id = "TOY-2-a"
defect = "TOY-2"
description = "..."
patch = """
--- a/ledger.py
+++ b/ledger.py
@@ -20,8 +20,6 @@
 ...
"""

[[sabotage]]
id = "MULTI"
defect = "D-7"
description = "two edits that together restore the old behaviour"
edits = [
  { file = "a.py", find = "x", replace = "y" },
  { file = "b.py", find = "p", replace = "q" },
]
expect = "fail"                     # default; "pass" makes a control row (below)
test_command = ["pytest", "-q", "tests/test_b.py::test_only_this"]  # per-row override
```

`{python}` in a command is replaced by the interpreter running the tool. A row may override `test_command`, `timeout`, `ran_pattern` and `error_patterns` (row patterns are added to the project's). Unknown keys are rejected, so a typo cannot silently turn a check off.

**Control rows.** A row with `expect = "pass"` must leave the tests passing. Use it to show that a general fix makes an older, specific fix redundant: take the specific fix out, keep the general one, and expect a pass. Pair it with a row that takes both out and expects a failure; otherwise the control row could pass because the test no longer exercises anything. The Apeiron project's FAIL-JOURNAL matrix uses this pair ("prevented" and "returns"); see the paper, §5.4.

## Outcomes and exit status

| Outcome | Meaning |
|---|---|
| `caught` | The tests failed with the sabotage in place (for a control row: they passed). |
| `missed` | The opposite. The guard is not shown to be tested, or the row is an equivalent mutant. |
| `errored` | The row proves nothing: stale anchor, ambiguous hunk, missing file, timeout, the command could not start, output matched an error pattern (for example a compile error), or the ran pattern was absent (no test ran). |

`run` exits 0 if every row is caught, 1 if any row is missed, 2 if none is missed but at least one errored, and 3 if the manifest is invalid or the baseline failed. `check` exits 0 or 2.

**Why a timeout is `errored`, not `caught`.** Several mutation-testing tools count a timeout as detected. A sabotage that makes a test hang has changed behaviour, but a hang can also come from the machine. Here a row must fail an assertion to count; a timeout is reported for a person to judge.

## Safeguards, and the incident behind each

Each safeguard below exists because its absence produced a wrong matrix in the Apeiron project's scripts (paper, §5).

| Safeguard | What goes wrong without it |
|---|---|
| **Baseline first.** Every distinct test command must pass before any sabotage; otherwise nothing runs (exit 3). | A suite that already fails "catches" every row. |
| **Exact anchors.** A `find` must occur exactly `count` times; a hunk must match one place. Otherwise the row is `errored`. | When code moves, a row silently stops applying. The project found 25 rows that had been printing "skipped" unnoticed. |
| **`check` command.** Applies every row in memory and runs no tests; cheap enough for every CI run. | Stale rows are found only when someone runs the whole matrix. |
| **Ran pattern and error patterns.** | A sabotage that does not compile, or a test filter that matches no test, is read as "survived" or "caught". |
| **Non-zero exit on any miss.** | The project found about 100 scripts that printed a gap and still exited 0. |
| **Restore with a later mtime.** | A restored file kept the backup's older timestamp, so an incremental build kept the sabotaged binary for the next test. |
| **SHA-256 check after restore.** | A file left sabotaged poisons every later row and the next commit. |
| **Copy mode by default; journal in in-place mode;** restore on SIGINT/SIGTERM and `restore` after a hard kill. | A killed run leaves sabotaged code in the working tree. |
| **One row at a time, all edits of a row or none.** | Two guards removed together hide which one the test relies on. |

## Choosing copy or in-place mode

Copy mode copies the project root once to a temporary directory. It never writes to your tree, but a large build directory makes the first build in the copy slow; list it in `copy_ignore` and point the build tool at a shared cache (for Cargo, `CARGO_TARGET_DIR` in `env`). In-place mode (`--inplace`) reuses your build state and is faster for large compiled projects. It writes each original to a journal before the first edit, and refuses to start while a journal from an interrupted run exists.

## Limits

- Rows run one after another. Parallel rows need separate copies and, for compiled languages, separate build directories.
- The unified-diff applier modifies existing files only; it does not create, delete or rename files.
- The tool cannot tell a test gap from an equivalent mutant. A missed row needs a person (or a reviewer) to decide which it is, and to write the reason down if the row is retired.
- Outcome classification is by exit status and output patterns. A test runner that exits 0 on failure, or prints nothing recognisable, needs its own `ran_pattern`.

## Licence

Apache-2.0. Each source file carries an SPDX line.

## Security model

- **A manifest is code.** Its `test_command` runs as you, with your permissions,
  like a Makefile target. Only run manifests you would run as scripts.
- **Edits stay inside the project root.** File paths in a manifest must be
  relative and may not contain `..`; every path is also resolved, links
  included, and a row whose file resolves outside the root is refused and
  recorded as errored. This holds in copy mode (which keeps links) and in place.
- **Journals are checked before anything is restored.** `restore` verifies every
  entry's hash and that every path stays inside the journal's root before it
  writes a single file.
- **No third-party dependencies.** The tool uses the Python standard library
  only, so there is no dependency supply chain to compromise.

Report a security problem privately, as [SECURITY.md](../../SECURITY.md) describes.
