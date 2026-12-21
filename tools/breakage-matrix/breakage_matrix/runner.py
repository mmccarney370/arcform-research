# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Arcform LLC
"""Apply each sabotage alone, run the tests, restore, and classify.

Two ways to keep the real code safe:

* copy (default): the project root is copied to a temporary directory once,
  and every sabotage is applied and undone there. The original tree is never
  written to.
* in place: the files are edited where they are. Before any write, the
  original bytes of every file a row touches are written to a journal file;
  they are put back in a `finally` block, on SIGINT and SIGTERM, and can be
  put back after a hard kill with `breakage-matrix restore <journal>`.

In both modes, every restored file is compared byte for byte (SHA-256) with
its original, and its modification time is set later than the sabotaged
write, so that incremental build tools cannot keep a sabotaged build.
"""

import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass, field
from typing import Callable, Dict, List, Optional

from . import OUTCOME_CAUGHT, OUTCOME_ERRORED, OUTCOME_MISSED
from .manifest import Manifest, Sabotage
from .patch import EditError

DEFAULT_IGNORE = [".git", "__pycache__", "*.pyc", ".breakage-matrix-journal.json"]
JOURNAL_NAME = ".breakage-matrix-journal.json"


@dataclass
class RunResult:
    returncode: Optional[int]
    seconds: float
    output: str
    timed_out: bool = False
    launch_error: Optional[str] = None


@dataclass
class RowResult:
    id: str
    defect: str
    description: str
    kind: str
    files: List[str]
    expect: str
    outcome: str
    detail: str
    seconds: float
    returncode: Optional[int] = None
    output_tail: str = ""


@dataclass
class BaselineResult:
    command: List[str]
    passed: bool
    detail: str
    seconds: float
    returncode: Optional[int] = None
    output_tail: str = ""


@dataclass
class MatrixResult:
    manifest: str
    name: str
    mode: str
    baseline: List[BaselineResult] = field(default_factory=list)
    rows: List[RowResult] = field(default_factory=list)
    started: str = ""
    seconds: float = 0.0
    aborted: Optional[str] = None

    def counts(self) -> Dict[str, int]:
        c = {OUTCOME_CAUGHT: 0, OUTCOME_MISSED: 0, OUTCOME_ERRORED: 0}
        for r in self.rows:
            c[r.outcome] += 1
        return c

    def to_dict(self) -> dict:
        d = asdict(self)
        d["summary"] = self.counts()
        d["summary"]["total"] = len(self.rows)
        return d


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_command(cmd: List[str], cwd: str, timeout: float, env: Dict[str, str]) -> RunResult:
    full_env = dict(os.environ)
    full_env.update(env)
    start = time.monotonic()
    try:
        p = subprocess.run(cmd, cwd=cwd, env=full_env, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout)
        out = p.stdout.decode("utf-8", "replace")
        return RunResult(p.returncode, time.monotonic() - start, out)
    except subprocess.TimeoutExpired as e:
        out = (e.output or b"").decode("utf-8", "replace") if isinstance(e.output, bytes) else (e.output or "")
        return RunResult(None, time.monotonic() - start, out, timed_out=True)
    except OSError as e:
        return RunResult(None, time.monotonic() - start, "", launch_error=str(e))


def classify(run: RunResult, expect: str, ran_pattern: Optional[str],
             error_patterns: List[str]) -> (str, str):
    """Return (outcome, detail) for one sabotaged run.

    A run counts only if the tests really ran: a timeout, a command that could
    not start, output matching an error pattern (for example a compile error)
    or output missing the ran pattern makes the row 'errored', never 'caught'.
    Otherwise a failing suite catches a row that expects failure, and a passing
    suite holds a control row that expects a pass.
    """
    if run.launch_error:
        return OUTCOME_ERRORED, f"test command could not start: {run.launch_error}"
    if run.timed_out:
        return OUTCOME_ERRORED, f"timed out after {run.seconds:.1f} s"
    for p in error_patterns:
        if re.search(p, run.output, re.MULTILINE):
            return OUTCOME_ERRORED, f"output matches error pattern {p!r} (did not run)"
    if ran_pattern and not re.search(ran_pattern, run.output, re.MULTILINE):
        return OUTCOME_ERRORED, f"output lacks ran pattern {ran_pattern!r} (tests may not have run)"
    failed = run.returncode != 0
    if expect == "fail":
        if failed:
            return OUTCOME_CAUGHT, f"tests failed (exit {run.returncode})"
        return OUTCOME_MISSED, "tests passed with the sabotage in place"
    if failed:
        return OUTCOME_MISSED, f"control row: tests failed (exit {run.returncode}) but should pass"
    return OUTCOME_CAUGHT, "control row: tests passed as expected"


def safe_join(root: str, rel: str) -> str:
    """Join `rel` to `root`, refusing any result that resolves outside `root`.

    Manifest paths are already checked to be relative and free of `..`, but a
    symbolic link inside the tree could still point outside it, and a write
    through it would change a file the run must not touch. The check resolves
    links on both sides, so it holds in copy mode (which keeps links) and in
    place.
    """
    if os.path.isabs(rel) or ".." in rel.replace("\\", "/").split("/"):
        raise EditError(f"path is not relative to the root: {rel}")
    real_root = os.path.realpath(root)
    joined = os.path.join(root, rel)
    if os.path.commonpath([real_root, os.path.realpath(joined)]) != real_root:
        raise EditError(f"path resolves outside the root (through a link?): {rel}")
    return joined


def _ignore(patterns: List[str]):
    return shutil.ignore_patterns(*(DEFAULT_IGNORE + patterns))


class Workspace:
    """A tree in which sabotages are applied and undone, one row at a time."""

    def __init__(self, root: str, mode: str = "copy", copy_ignore: Optional[List[str]] = None,
                 journal_path: Optional[str] = None):
        if mode not in ("copy", "inplace"):
            raise ValueError("mode must be 'copy' or 'inplace'")
        self.source_root = root
        self.mode = mode
        self._tmp: Optional[str] = None
        self.copy_ignore = copy_ignore or []
        self.journal_path = journal_path or os.path.join(root, JOURNAL_NAME)
        self._saved: Dict[str, bytes] = {}
        self._old_handlers = {}

    def __enter__(self):
        if self.mode == "copy":
            self._tmp = tempfile.mkdtemp(prefix="breakage-matrix-")
            self.root = os.path.join(self._tmp, "tree")
            shutil.copytree(self.source_root, self.root, ignore=_ignore(self.copy_ignore),
                            symlinks=True)
        else:
            self.root = self.source_root
            if os.path.exists(self.journal_path):
                raise RuntimeError(
                    f"a journal from an interrupted run exists: {self.journal_path}; "
                    "run 'breakage-matrix restore' on it first")
            for sig in (signal.SIGINT, signal.SIGTERM):
                try:
                    self._old_handlers[sig] = signal.signal(sig, self._on_signal)
                except ValueError:  # not in the main thread
                    pass
        return self

    def _on_signal(self, signum, frame):
        raise KeyboardInterrupt(f"signal {signum}")

    def __exit__(self, *exc):
        try:
            self.restore()
        finally:
            for sig, h in self._old_handlers.items():
                signal.signal(sig, h)
            if self._tmp:
                shutil.rmtree(self._tmp, ignore_errors=True)
        return False

    def path(self, rel: str) -> str:
        return safe_join(self.root, rel)

    def _write_journal(self):
        if self.mode != "inplace":
            return
        data = {rel: {"sha256": sha256(b), "hex": b.hex()} for rel, b in self._saved.items()}
        tmp = self.journal_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump({"root": self.root, "files": data}, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.journal_path)

    def apply(self, sabotage: Sabotage):
        """Apply every edit of one row. On any error nothing stays changed."""
        new_text: Dict[str, str] = {}
        for e in sabotage.edits:
            p = self.path(e.path)
            if e.path not in new_text:
                if not os.path.isfile(p):
                    raise EditError(f"file not found: {e.path}")
                with open(p, "rb") as f:
                    raw = f.read()
                self._saved.setdefault(e.path, raw)
                new_text[e.path] = raw.decode("utf-8")
            new_text[e.path] = e.apply(new_text[e.path])
        self._write_journal()  # originals are on disk before the first write
        for rel, text in new_text.items():
            with open(self.path(rel), "w", encoding="utf-8", newline="") as f:
                f.write(text)

    def restore(self):
        """Put back every saved file and check it byte for byte."""
        problems = []
        had_files = bool(self._saved)
        for rel, raw in self._saved.items():
            p = self.path(rel)
            try:
                before = os.stat(p).st_mtime_ns
            except OSError:
                before = 0
            with open(p, "wb") as f:
                f.write(raw)
            now = max(time.time_ns(), before + 1_000_000)
            os.utime(p, ns=(now, now))
            with open(p, "rb") as f:
                if sha256(f.read()) != sha256(raw):
                    problems.append(rel)
        self._saved.clear()
        if (self.mode == "inplace" and had_files and not problems
                and os.path.exists(self.journal_path)):
            os.remove(self.journal_path)
        if problems:
            raise RuntimeError(f"files not restored exactly: {problems}")


def restore_from_journal(journal_path: str) -> List[str]:
    """Recover after a hard kill of an in-place run."""
    with open(journal_path) as f:
        data = json.load(f)
    # Check every entry before writing anything, so a damaged or hostile
    # journal cannot change files outside its root or leave a partial restore.
    planned = []
    for rel, entry in data["files"].items():
        raw = bytes.fromhex(entry["hex"])
        if sha256(raw) != entry["sha256"]:
            raise RuntimeError(f"journal entry for {rel} is corrupt")
        try:
            planned.append((rel, safe_join(data["root"], rel), raw))
        except EditError as e:
            raise RuntimeError(f"journal entry refused: {e}") from None
    restored = []
    for rel, p, raw in planned:
        with open(p, "wb") as f:
            f.write(raw)
        now = time.time_ns()
        os.utime(p, ns=(now, now))
        restored.append(rel)
    os.remove(journal_path)
    return restored


def _tail(text: str, n: int) -> str:
    return text[-n:] if n > 0 else ""


def run_matrix(manifest: Manifest, mode: str = "copy", only: Optional[List[str]] = None,
               baseline: bool = True,
               progress: Optional[Callable[[str], None]] = None) -> MatrixResult:
    say = progress or (lambda s: None)
    rows = [s for s in manifest.sabotages if not only or s.id in only or s.defect in only]
    result = MatrixResult(manifest=manifest.path, name=manifest.name, mode=mode,
                          started=time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    if not rows:
        result.aborted = "no sabotage rows selected"
        return result
    t0 = time.monotonic()
    with Workspace(manifest.root, mode, manifest.copy_ignore) as ws:
        if baseline:
            # A suite that already fails would "catch" every sabotage.
            seen = []
            for s in rows:
                key = (tuple(s.test_command), s.ran_pattern, tuple(s.error_patterns))
                if key in seen:
                    continue
                seen.append(key)
                say(f"baseline: {' '.join(s.test_command)}")
                run = run_command(s.test_command, ws.root, s.timeout, manifest.env)
                outcome, detail = classify(run, "pass", s.ran_pattern, s.error_patterns)
                ok = outcome == OUTCOME_CAUGHT
                result.baseline.append(BaselineResult(
                    command=s.test_command, passed=ok,
                    detail="passes before any sabotage" if ok else detail,
                    seconds=round(run.seconds, 3), returncode=run.returncode,
                    output_tail=_tail(run.output, manifest.output_tail)))
                if not ok:
                    result.aborted = "baseline failed: the tests must pass before any sabotage"
                    result.seconds = round(time.monotonic() - t0, 3)
                    return result
        for s in rows:
            say(f"{s.id}: {s.description}")
            start = time.monotonic()
            try:
                ws.apply(s)
            except EditError as e:
                ws.restore()
                result.rows.append(RowResult(
                    s.id, s.defect, s.description, s.kind, s.files, s.expect,
                    OUTCOME_ERRORED, str(e), round(time.monotonic() - start, 3)))
                continue
            try:
                run = run_command(s.test_command, ws.root, s.timeout, manifest.env)
            finally:
                ws.restore()
            outcome, detail = classify(run, s.expect, s.ran_pattern, s.error_patterns)
            result.rows.append(RowResult(
                s.id, s.defect, s.description, s.kind, s.files, s.expect, outcome, detail,
                round(run.seconds, 3), run.returncode, _tail(run.output, manifest.output_tail)))
            say(f"  -> {outcome.upper()} ({detail})")
    result.seconds = round(time.monotonic() - t0, 3)
    return result


def check_anchors(manifest: Manifest) -> List[str]:
    """Apply every row to an in-memory copy and report rows that no longer apply.

    Runs no tests and writes nothing: cheap enough for every CI run.
    """
    problems = []
    for s in manifest.sabotages:
        texts: Dict[str, str] = {}
        try:
            for e in s.edits:
                p = safe_join(manifest.root, e.path)
                if e.path not in texts:
                    if not os.path.isfile(p):
                        raise EditError(f"file not found: {e.path}")
                    with open(p, encoding="utf-8", newline="") as f:
                        texts[e.path] = f.read()
                texts[e.path] = e.apply(texts[e.path])
        except EditError as e:
            problems.append(f"{s.id}: {e}")
    return problems
