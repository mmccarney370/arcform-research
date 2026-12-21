# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""Read and check a sabotage manifest (TOML or JSON).

A manifest has one [project] table and a list of [[sabotage]] rows:

    [project]
    name = "toy-ledger"
    root = "."                       # relative to the manifest file
    test_command = ["{python}", "-m", "unittest", "-q"]
    timeout = 300                    # seconds per test run
    error_patterns = ["SyntaxError"] # output that means "did not run", not "caught"
    ran_pattern = "Ran [1-9]"        # output that must appear for a run to count

    [[sabotage]]
    id = "TOY-1-a"
    defect = "TOY-1"
    description = "the balance check is removed (as before)"
    file = "ledger.py"
    find = "if balances.get(sender, 0) < amount:"
    replace = "if False:"

A row may instead give `patch` (a unified diff) or `edits` (a list of
{file, find, replace, count} tables). A row may override `test_command`,
`timeout`, `ran_pattern` and `error_patterns`, and may set
`expect = "pass"` for a control row (see README.md).
"""

import json
import os
import re
import shlex
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .patch import EditError, FindReplace, parse_unified_diff

try:  # Python 3.11+
    import tomllib  # type: ignore
except ImportError:  # pragma: no cover - exercised only on Python < 3.11
    tomllib = None


class ManifestError(Exception):
    """The manifest is malformed."""


_ROW_KEYS = {
    "id", "defect", "description", "file", "find", "replace", "count", "patch",
    "edits", "test_command", "timeout", "expect", "ran_pattern", "error_patterns",
    "tags",
}
_PROJECT_KEYS = {
    "name", "root", "test_command", "timeout", "error_patterns", "ran_pattern",
    "copy_ignore", "output_tail", "env",
}


@dataclass
class Sabotage:
    id: str
    defect: str
    description: str
    edits: list
    test_command: List[str]
    timeout: float
    expect: str = "fail"
    ran_pattern: Optional[str] = None
    error_patterns: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    kind: str = "find/replace"

    @property
    def files(self) -> List[str]:
        seen: List[str] = []
        for e in self.edits:
            if e.path not in seen:
                seen.append(e.path)
        return seen


@dataclass
class Manifest:
    path: str
    name: str
    root: str
    test_command: List[str]
    timeout: float
    sabotages: List[Sabotage]
    error_patterns: List[str] = field(default_factory=list)
    ran_pattern: Optional[str] = None
    copy_ignore: List[str] = field(default_factory=list)
    output_tail: int = 2000
    env: Dict[str, str] = field(default_factory=dict)


def _command(value: Any, where: str) -> List[str]:
    if isinstance(value, str):
        cmd = shlex.split(value)
    elif isinstance(value, list) and all(isinstance(x, str) for x in value):
        cmd = list(value)
    else:
        raise ManifestError(f"{where}: test_command must be a string or a list of strings")
    if not cmd:
        raise ManifestError(f"{where}: test_command is empty")
    return [sys.executable if part == "{python}" else part.replace("{python}", sys.executable)
            for part in cmd]


def _patterns(value: Any, where: str) -> List[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        raise ManifestError(f"{where}: error_patterns must be a list of strings")
    for p in value:
        try:
            re.compile(p)
        except re.error as e:
            raise ManifestError(f"{where}: bad regular expression {p!r}: {e}") from e
    return value


def load_data(path: str) -> Dict[str, Any]:
    with open(path, "rb") as f:
        raw = f.read()
    if path.endswith(".json"):
        try:
            return json.loads(raw.decode("utf-8"))
        except ValueError as e:
            raise ManifestError(f"{path}: invalid JSON: {e}") from e
    if path.endswith(".toml"):
        if tomllib is None:
            raise ManifestError("TOML manifests need Python 3.11 or later; use JSON instead")
        try:
            return tomllib.loads(raw.decode("utf-8"))
        except Exception as e:  # tomllib.TOMLDecodeError
            raise ManifestError(f"{path}: invalid TOML: {e}") from e
    raise ManifestError(f"{path}: manifest must end in .toml or .json")


def _edits_of(row: Dict[str, Any], where: str):
    forms = [k for k in ("patch", "edits", "find") if k in row]
    if len(forms) != 1:
        raise ManifestError(f"{where}: give exactly one of 'patch', 'edits' or 'file'+'find'+'replace'")
    if "patch" in row:
        if not isinstance(row["patch"], str):
            raise ManifestError(f"{where}: patch must be a string holding a unified diff")
        try:
            return parse_unified_diff(row["patch"]), "unified diff"
        except EditError as e:
            raise ManifestError(f"{where}: {e}") from e
    items = row["edits"] if "edits" in row else [row]
    if not isinstance(items, list) or not items:
        raise ManifestError(f"{where}: edits must be a non-empty list")
    out = []
    for n, e in enumerate(items):
        w = f"{where}, edit {n + 1}" if "edits" in row else where
        for k in ("file", "find", "replace"):
            if not isinstance(e.get(k), str):
                raise ManifestError(f"{w}: '{k}' must be a string")
        if e["find"] == "":
            raise ManifestError(f"{w}: 'find' must not be empty")
        if e["find"] == e["replace"]:
            raise ManifestError(f"{w}: 'replace' equals 'find', so the row changes nothing")
        count = e.get("count", 1)
        if not isinstance(count, int) or count < 1:
            raise ManifestError(f"{w}: count must be a positive integer")
        out.append(FindReplace(path=e["file"], find=e["find"], replace=e["replace"], count=count))
    return out, ("find/replace" if len(out) == 1 else f"{len(out)} find/replace edits")


def parse(data: Dict[str, Any], path: str = "<manifest>") -> Manifest:
    if not isinstance(data, dict):
        raise ManifestError(f"{path}: top level must be a table/object")
    project = data.get("project", {})
    if not isinstance(project, dict):
        raise ManifestError(f"{path}: [project] must be a table")
    unknown = set(project) - _PROJECT_KEYS
    if unknown:
        raise ManifestError(f"{path}: unknown [project] keys: {sorted(unknown)}")
    if "test_command" not in project:
        raise ManifestError(f"{path}: [project] needs test_command")
    base_dir = os.path.dirname(os.path.abspath(path)) if path != "<manifest>" else os.getcwd()
    root = os.path.normpath(os.path.join(base_dir, project.get("root", ".")))
    timeout = float(project.get("timeout", 600))
    if timeout <= 0:
        raise ManifestError(f"{path}: timeout must be positive")
    cmd = _command(project["test_command"], f"{path} [project]")
    err = _patterns(project.get("error_patterns"), f"{path} [project]")
    ran = project.get("ran_pattern")
    if ran is not None:
        _patterns(ran, f"{path} [project] ran_pattern")
    env = project.get("env", {})
    if not isinstance(env, dict) or not all(isinstance(v, str) for v in env.values()):
        raise ManifestError(f"{path}: [project] env must map names to strings")

    rows = data.get("sabotage", [])
    if not isinstance(rows, list) or not rows:
        raise ManifestError(f"{path}: no [[sabotage]] rows")
    sabotages: List[Sabotage] = []
    ids = set()
    for n, row in enumerate(rows):
        where = f"{path}, sabotage {n + 1}"
        if not isinstance(row, dict):
            raise ManifestError(f"{where}: must be a table")
        unknown = set(row) - _ROW_KEYS
        if unknown:
            raise ManifestError(f"{where}: unknown keys: {sorted(unknown)}")
        for k in ("id", "defect", "description"):
            if not isinstance(row.get(k), str) or not row[k].strip():
                raise ManifestError(f"{where}: '{k}' is required")
        if row["id"] in ids:
            raise ManifestError(f"{where}: duplicate id {row['id']!r}")
        ids.add(row["id"])
        expect = row.get("expect", "fail")
        if expect not in ("fail", "pass"):
            raise ManifestError(f"{where}: expect must be 'fail' or 'pass'")
        edits, kind = _edits_of(row, where)
        for e in edits:
            if os.path.isabs(e.path) or ".." in e.path.replace("\\", "/").split("/"):
                raise ManifestError(f"{where}: file paths must be relative and inside the root: {e.path}")
        ran_row = row.get("ran_pattern", ran)
        if ran_row is not None:
            _patterns(ran_row, f"{where} ran_pattern")
        sabotages.append(Sabotage(
            id=row["id"], defect=row["defect"], description=row["description"],
            edits=edits,
            test_command=_command(row["test_command"], where) if "test_command" in row else cmd,
            timeout=float(row.get("timeout", timeout)),
            expect=expect,
            ran_pattern=ran_row,
            error_patterns=err + _patterns(row.get("error_patterns"), where),
            tags=list(row.get("tags", [])),
            kind=kind,
        ))
    return Manifest(
        path=path, name=str(project.get("name", os.path.basename(root))), root=root,
        test_command=cmd, timeout=timeout, sabotages=sabotages, error_patterns=err,
        ran_pattern=ran, copy_ignore=list(project.get("copy_ignore", [])),
        output_tail=int(project.get("output_tail", 2000)), env=dict(env),
    )


def load(path: str) -> Manifest:
    return parse(load_data(path), path)
