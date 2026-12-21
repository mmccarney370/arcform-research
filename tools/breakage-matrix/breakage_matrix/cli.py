# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""Command line: run, check and restore.

    breakage-matrix run MANIFEST [--md FILE] [--json FILE] [--only ID ...]
                                 [--inplace] [--no-baseline] [--label TEXT] [--quiet]
    breakage-matrix check MANIFEST        # anchors only; runs no tests
    breakage-matrix restore JOURNAL       # after a hard kill of an --inplace run

Exit status of `run`: 0 all caught; 1 at least one sabotage missed; 2 none
missed but at least one errored; 3 the baseline failed or the manifest is bad.
"""

import argparse
import sys

from . import (EXIT_ALL_CAUGHT, EXIT_BASELINE_OR_USAGE, EXIT_ERRORED, EXIT_MISSED,
               OUTCOME_ERRORED, OUTCOME_MISSED, __version__)
from .manifest import ManifestError, load
from .report import to_json, to_markdown, verdict
from .runner import check_anchors, restore_from_journal, run_matrix


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="breakage-matrix",
        description="Re-introduce each fixed defect on its own and check that the tests fail.")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    r = sub.add_parser("run", help="run the matrix")
    r.add_argument("manifest")
    r.add_argument("--md", metavar="FILE", help="write the Markdown matrix here")
    r.add_argument("--json", metavar="FILE", help="write the JSON matrix here")
    r.add_argument("--only", nargs="+", metavar="ID", help="only these row ids or defect ids")
    r.add_argument("--inplace", action="store_true",
                   help="edit files where they are (journalled, always restored) instead of a copy")
    r.add_argument("--no-baseline", action="store_true",
                   help="skip the check that the tests pass before any sabotage (not advised)")
    r.add_argument("--label", default="", help="free text recorded with the result, e.g. a commit")
    r.add_argument("--quiet", action="store_true", help="print only the verdict")

    c = sub.add_parser("check", help="check that every row still applies; runs no tests")
    c.add_argument("manifest")

    s = sub.add_parser("restore", help="restore files from the journal of an interrupted --inplace run")
    s.add_argument("journal")
    return p


def main(argv=None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "restore":
        for rel in restore_from_journal(args.journal):
            print(f"restored {rel}")
        return 0
    try:
        manifest = load(args.manifest)
    except (ManifestError, OSError) as e:
        print(f"breakage-matrix: {e}", file=sys.stderr)
        return EXIT_BASELINE_OR_USAGE
    if args.command == "check":
        problems = check_anchors(manifest)
        for p in problems:
            print(p)
        print(f"{len(manifest.sabotages)} rows checked, {len(problems)} stale")
        return EXIT_ERRORED if problems else EXIT_ALL_CAUGHT

    progress = None if args.quiet else (lambda s: print(s, flush=True))
    result = run_matrix(manifest, mode="inplace" if args.inplace else "copy",
                        only=args.only, baseline=not args.no_baseline, progress=progress)
    if args.md:
        with open(args.md, "w", encoding="utf-8") as f:
            f.write(to_markdown(result, args.label))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            f.write(to_json(result, args.label) + "\n")
    if not args.md and not args.quiet:
        print()
        print(to_markdown(result, args.label))
    print(verdict(result))
    if result.aborted:
        return EXIT_BASELINE_OR_USAGE
    counts = result.counts()
    if counts[OUTCOME_MISSED]:
        return EXIT_MISSED
    if counts[OUTCOME_ERRORED]:
        return EXIT_ERRORED
    return EXIT_ALL_CAUGHT


if __name__ == "__main__":
    sys.exit(main())
