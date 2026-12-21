# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The Apeiron Project contributors
"""Edits that a sabotage makes: find/replace and unified diffs.

Both kinds refuse to guess. A find/replace anchor must occur exactly the
number of times the manifest states (one by default), and each diff hunk must
match exactly one place in the file. An anchor that no longer matches is
reported as a stale anchor, never silently skipped: a matrix that skips a row
has stopped testing its guard without saying so.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


class EditError(Exception):
    """A sabotage could not be applied as written (stale anchor, bad diff)."""


@dataclass
class FindReplace:
    path: str
    find: str
    replace: str
    count: int = 1

    def apply(self, text: str) -> str:
        found = text.count(self.find)
        if found != self.count:
            raise EditError(
                f"stale anchor in {self.path}: expected {self.count} "
                f"occurrence(s), found {found}"
            )
        return text.replace(self.find, self.replace)


@dataclass
class Hunk:
    old_start: int
    old_lines: List[str] = field(default_factory=list)
    new_lines: List[str] = field(default_factory=list)


@dataclass
class FilePatch:
    path: str
    hunks: List[Hunk] = field(default_factory=list)

    def apply(self, text: str) -> str:
        return apply_hunks(self.path, text, self.hunks)


_HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def _strip_prefix(name: str) -> str:
    name = name.strip().split("\t")[0]
    if name.startswith(("a/", "b/")):
        name = name[2:]
    return name


def parse_unified_diff(diff: str) -> List[FilePatch]:
    """Parse a unified diff (as `git diff` or `diff -u` writes it).

    Only modifications of existing files are supported: a sabotage puts an old
    defect back into code that exists, it does not create or delete files.
    """
    patches: List[FilePatch] = []
    current: Optional[FilePatch] = None
    hunk: Optional[Hunk] = None
    old_name: Optional[str] = None
    lines = diff.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("--- "):
            old_name = line[4:]
            i += 1
            if i >= len(lines) or not lines[i].startswith("+++ "):
                raise EditError("unified diff: '---' line not followed by '+++'")
            new_name = lines[i][4:]
            if "/dev/null" in old_name or "/dev/null" in new_name:
                raise EditError("unified diff: creating or deleting files is not supported")
            current = FilePatch(path=_strip_prefix(new_name))
            patches.append(current)
            hunk = None
        elif line.startswith("@@"):
            m = _HUNK_RE.match(line)
            if not m or current is None:
                raise EditError(f"unified diff: bad hunk header: {line!r}")
            hunk = Hunk(old_start=int(m.group(1)))
            current.hunks.append(hunk)
        elif hunk is not None and line.startswith(" "):
            hunk.old_lines.append(line[1:])
            hunk.new_lines.append(line[1:])
        elif hunk is not None and line == "":
            # Some editors strip the single space of an empty context line.
            hunk.old_lines.append("")
            hunk.new_lines.append("")
        elif hunk is not None and line.startswith("-"):
            hunk.old_lines.append(line[1:])
        elif hunk is not None and line.startswith("+"):
            hunk.new_lines.append(line[1:])
        elif line.startswith("\\"):
            pass  # "\ No newline at end of file": newline style is kept per file
        else:
            # Headers such as "diff --git" or "index ..." and free text end a hunk.
            hunk = None
        i += 1
    if not patches:
        raise EditError("unified diff: no file headers found")
    for p in patches:
        if not p.hunks:
            raise EditError(f"unified diff: no hunks for {p.path}")
    return patches


def _split(text: str) -> Tuple[List[str], str, bool]:
    newline = "\r\n" if "\r\n" in text else "\n"
    trailing = text.endswith(("\n", "\r\n"))
    return text.splitlines(), newline, trailing


def _find_all(haystack: List[str], needle: List[str]) -> List[int]:
    if not needle:
        return []
    n = len(needle)
    return [k for k in range(len(haystack) - n + 1) if haystack[k:k + n] == needle]


def apply_hunks(path: str, text: str, hunks: List[Hunk]) -> str:
    lines, newline, trailing = _split(text)
    offset = 0
    for h in hunks:
        if not h.old_lines:
            raise EditError(f"{path}: a hunk with no context or removed lines cannot be placed")
        matches = _find_all(lines, h.old_lines)
        expected = h.old_start - 1 + offset
        if len(matches) == 1:
            at = matches[0]
        elif expected in matches:
            at = expected  # ambiguous text, but the stated line number decides
        elif not matches:
            raise EditError(f"stale anchor in {path}: hunk at line {h.old_start} does not match")
        else:
            raise EditError(
                f"ambiguous hunk in {path}: hunk at line {h.old_start} matches "
                f"{len(matches)} places; add context lines"
            )
        lines[at:at + len(h.old_lines)] = h.new_lines
        offset += len(h.new_lines) - len(h.old_lines)
    out = newline.join(lines)
    if trailing:
        out += newline
    return out


def edits_by_file(edits) -> Dict[str, list]:
    """Group edits (FindReplace or FilePatch) by the file they touch, in order."""
    grouped: Dict[str, list] = {}
    for e in edits:
        grouped.setdefault(e.path, []).append(e)
    return grouped
