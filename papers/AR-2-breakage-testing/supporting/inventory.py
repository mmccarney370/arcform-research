#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""Regenerate Tables 2 and 3 and the safeguard counts of paper AR-2.

Reads the sabotage scripts of an Apeiron checkout WITHOUT running them: each
script's top-level imports and assignments are evaluated (as the project's own
scripts/ci/check_sabotage_anchors.py does) so that file-name constants resolve,
and the rows of its `S = [...]` list are read from the syntax tree.

    python3 inventory.py /path/to/apeiron-network          # Markdown to stdout
    python3 inventory.py /path/to/apeiron-network --json   # machine-readable

Written for commit e6b37f6 of the Apeiron repository. The edit-kind
classification is a textual heuristic (see `kind`), not a hand check.
"""
import ast
import collections
import glob
import json
import os
import re
import statistics
import sys


def rows_of(path):
    tree = ast.parse(open(path).read())
    ns = {"__file__": os.path.abspath(path), "__name__": "inventory"}
    rows = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "S":
            rows = node.value.elts
            break
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.Assign, ast.AnnAssign, ast.FunctionDef)):
            exec(compile(ast.Module([node], []), path, "exec"), ns)
    if rows is None:
        raise SystemExit(f"{path}: no S = [...] list")
    out = []
    for row in rows:
        vals = [eval(compile(ast.Expression(e), path, "eval"), ns) for e in row.elts]
        name = " ".join(v for v in vals[:2] if isinstance(v, str))
        edits = next((v for v in vals if isinstance(v, list) and v and isinstance(v[0], tuple)), None)
        if edits is None:
            i = next((k for k, v in enumerate(vals)
                      if isinstance(v, str) and v.endswith((".rs", ".toml", ".py", ".ts"))), None)
            edits = [] if i is None else [(vals[i], vals[i + 1], vals[i + 2])]
        out.append((name, edits))
    return out


FORCE = re.compile(r"\bif (false|true)\b|false &&|\|\| true|&& false")


def kind(old, new):
    if old is None or new is None:
        return "special"
    if new.strip() == "":
        return "delete statement(s)"
    if FORCE.search(new) and not FORCE.search(old):
        return "force condition"
    if "let _ =" in new or ".ok()" in new or "Ok(())" in new or "Ok::<" in new:
        return "discard result/check"
    if re.sub(r"\d+", "#", old) == re.sub(r"\d+", "#", new) and re.findall(r"\d+", old) != re.findall(r"\d+", new):
        return "change constant"
    if len(new) < len(old) and all(line in old for line in new.splitlines() if line.strip()):
        return "delete part"
    return "other rewrite"


SAFEGUARDS = {
    "non-zero exit on a gap": r"(SystemExit|sys\.exit)\(0 if ok else 1\)",
    "restore with refreshed mtime": r"os\.utime",
    "compile errors reported apart": r"could not compile|DID NOT COMPILE",
    "per-run timeout": r"timeout=",
    "test-did-not-run detected": r"running 1 test|DID NOT RUN|NOT RUN|NO SUCH TEST|1 passed",
    "baseline before sabotage": r"before any sabotage|does not pass before|unsabotaged",
}


def main(argv):
    repo = argv[1] if len(argv) > 1 else "."
    sab = os.path.join(repo, "scripts", "sabotage")
    scripts = sorted(glob.glob(os.path.join(sab, "*.py")))
    per, kinds, langs, files = {}, collections.Counter(), collections.Counter(), set()
    as_before = multi = edits_total = 0
    for p in scripts:
        rows = rows_of(p)
        per[os.path.basename(p)] = len(rows)
        for name, edits in rows:
            as_before += "as before" in name
            multi += len(edits) > 1
            edits_total += len(edits)
            if edits:
                f, old, new = edits[0]
                kinds[kind(old, new)] += 1
                langs[os.path.splitext(f)[1]] += 1
                for e in edits:
                    files.add(os.path.basename(e[0]))
            else:
                kinds["special"] += 1
    texts = {os.path.basename(p): open(p).read() for p in scripts}
    safeguards = {k: sum(bool(re.search(rx, t)) for t in texts.values()) for k, rx in SAFEGUARDS.items()}
    not_a_row = sum(len(re.findall(r"#\s*not a row", t, re.I)) for t in texts.values())
    retired = sum(len(re.findall(r"RETIRED|Retired by", t)) for t in texts.values())
    counts = list(per.values())
    total = sum(counts)
    result = {
        "scripts": len(scripts), "rows": total, "edits": edits_total,
        "rows_per_script": {"min": min(counts), "median": statistics.median(counts), "max": max(counts)},
        "as_before": as_before, "multi_edit_rows": multi, "distinct_files": len(files),
        "languages": dict(langs), "edit_kinds": dict(kinds.most_common()),
        "safeguards": safeguards, "not_a_row": not_a_row, "retired": retired,
        "largest": sorted(per.items(), key=lambda kv: -kv[1])[:3],
    }
    if "--json" in argv:
        print(json.dumps(result, indent=2))
        return
    print(f"| Scripts | {result['scripts']} |\n| Rows | {total} |\n| Edits | {edits_total} |")
    print(f"| Rows per script min/median/max | {min(counts)} / {statistics.median(counts)} / {max(counts)} |")
    print(f"| As before | {as_before} ({100 * as_before / total:.0f}%) |\n| Multi-edit rows | {multi} |")
    print(f"| Distinct files | {len(files)} |\n| Languages | {dict(langs)} |")
    print(f"| Not a row / retired | {not_a_row} / {retired} |\n")
    print("| Edit kind | Rows | Share |\n|---|---|---|")
    for k, v in kinds.most_common():
        print(f"| {k} | {v} | {100 * v / total:.0f}% |")
    print("\n| Safeguard | Scripts |\n|---|---|")
    for k, v in safeguards.items():
        print(f"| {k} | {v} |")


if __name__ == "__main__":
    main(sys.argv)
