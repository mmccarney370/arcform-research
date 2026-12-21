# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""Write a matrix as Markdown and as JSON."""

import json

from . import OUTCOME_CAUGHT, OUTCOME_ERRORED, OUTCOME_MISSED, __version__
from .runner import MatrixResult


def _cell(text: str, limit: int = 160) -> str:
    text = " ".join(str(text).split())
    if len(text) > limit:
        text = text[: limit - 1] + "…"
    return text.replace("|", "\\|")


def verdict(result: MatrixResult) -> str:
    if result.aborted:
        return f"NOT RUN: {result.aborted}"
    c = result.counts()
    n = len(result.rows)
    if c[OUTCOME_MISSED] == 0 and c[OUTCOME_ERRORED] == 0:
        return f"ALL CAUGHT ({c[OUTCOME_CAUGHT]} of {n})"
    parts = []
    if c[OUTCOME_MISSED]:
        parts.append(f"{c[OUTCOME_MISSED]} missed")
    if c[OUTCOME_ERRORED]:
        parts.append(f"{c[OUTCOME_ERRORED]} errored")
    return f"GAPS: {', '.join(parts)}; {c[OUTCOME_CAUGHT]} of {n} caught"


def to_markdown(result: MatrixResult, label: str = "") -> str:
    lines = [f"# Breakage matrix: {result.name}", ""]
    lines.append(f"**Result:** {verdict(result)}  ")
    lines.append(f"**Manifest:** `{result.manifest}`  ")
    if label:
        lines.append(f"**Label:** {label}  ")
    lines.append(f"**Mode:** {result.mode} · **Started:** {result.started} · "
                 f"**Wall time:** {result.seconds:.2f} s · breakage-matrix {__version__}")
    lines.append("")
    if result.baseline:
        lines += ["## Baseline (no sabotage)", "", "| Command | Result | Time (s) |", "|---|---|---|"]
        for b in result.baseline:
            lines.append(f"| `{_cell(' '.join(b.command), 80)}` | "
                         f"{'passes' if b.passed else 'FAILS: ' + _cell(b.detail)} | {b.seconds:.2f} |")
        lines.append("")
    if result.rows:
        lines += ["## Matrix", "",
                  "| # | ID | Defect | Sabotage | Files | Expect | Outcome | Time (s) | Detail |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for n, r in enumerate(result.rows, 1):
            expect = "tests fail" if r.expect == "fail" else "tests pass (control)"
            outcome = {OUTCOME_CAUGHT: "caught", OUTCOME_MISSED: "**MISSED**",
                       OUTCOME_ERRORED: "*errored*"}[r.outcome]
            lines.append(
                f"| {n} | {_cell(r.id, 40)} | {_cell(r.defect, 30)} | {_cell(r.description)} | "
                f"{_cell(', '.join(r.files), 80)} | {expect} | {outcome} | {r.seconds:.2f} | "
                f"{_cell(r.detail)} |")
        lines.append("")
        lines += [
            "**caught**: the tests failed with the sabotage in place (for a control row: "
            "they passed, as the row expects). **missed**: the opposite; the guard is not "
            "shown to be tested. **errored**: the row proves nothing either way (stale "
            "anchor, timeout, the tests did not run).", ""]
    return "\n".join(lines)


def to_json(result: MatrixResult, label: str = "") -> str:
    d = result.to_dict()
    d["tool"] = "breakage-matrix"
    d["version"] = __version__
    d["verdict"] = verdict(result)
    if label:
        d["label"] = label
    return json.dumps(d, indent=2, sort_keys=False)
