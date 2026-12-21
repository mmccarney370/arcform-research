# RN-1: Executable review findings, matrix decay, and a guard that could not fail

| Field | Value |
|---|---|
| Note | RN-1 (research note, version 1.0) |
| Date | 2026-12-21 |
| Track | B: Assurance for AI-built software |
| Review round | Consensus-rules version 145 of the Apeiron project: the review of its opening list (2026-12-20) and the review of its first phase (2026-12-21) |
| Apeiron commits | `2e08c48` → `e6b37f6` (first review) and `e6b37f6` → `f6175ef` (second review); `f6175ef` is now the Apeiron main branch |
| Related | [AR-2](../papers/AR-2-breakage-testing/paper.md) §5.3 and Propositions 2 and 4 · [review protocol](../methodology/review-protocol.md) · [incident catalogue](../data/incidents/README.md) |
| Status | Research note: a dated record of what one review round showed about method. Not peer reviewed. |

Evidence labels follow [methodology/evidence-labels.md](../methodology/evidence-labels.md). Figures marked [M: project record] come from the Apeiron project's own check-in and review records, which are not published; under rule 5 of that file they are used here only for facts about process.

## Summary

This note records three things one review round taught us about checking AI-written consensus code.

1. **Reviewers who write failing tests.** In the first review of this round, reviewers only read the diff. In the second, each sub-reviewer also wrote new tests that assert the correct behaviour, and the lead reviewer ran all of them. Of 24 such tests, 13 failed on the reviewed code and became the builder's acceptance tests; the other 11 passed and confirmed the parts they covered. A finding that arrives as a failing test cannot be argued away and is already the regression test for its fix.
2. **Sabotage matrices decay.** When the full matrix ran on the new code, 6 of 118 scripts needed attention before every row was caught again. In 3 of the 6, the cause was a later, unrelated change: a new cheap check now refused a test's input before the guarded code ran (AR-2's masking, introduced after the fact), a scheduling change moved a test off the code path it was written to reach, and rows still pointed at handlers that had been deleted. A row that was caught once is evidence about the code as it was then.
3. **A surviving row can mean a broken guard, not a weak test.** One row that removed a height limit survived because the limit was true for every input: it was computed partly from the value it was meant to limit. The matrix found a defect in the code that every test had passed. This matters for how surviving rows are retired: "removing this guard changes nothing" can mean that the row is equivalent, or that the guard never worked.

## 1. The round

| | First review | Second review |
|---|---|---|
| Date | 2026-12-20 | 2026-12-21 |
| Diff reviewed | `2e08c48..e6b37f6`: 73 files, +3,344 / −2,035 lines [M: `git diff --shortstat`] | `e6b37f6..f6175ef`: 190 files, +5,044 / −2,545 lines, 7 commits [M: `git diff --shortstat`, `git log`] |
| Sub-reviewers | 4, by area, read-only | 6, by area; each may add new test files in its own copy and must not edit existing files |
| Builds or test runs by the reviewer | none | every reviewer test run by the lead reviewer on the project's pinned toolchain |
| How findings were graded | read in code; the lead re-read each load-bearing claim | `[run]` a test shows it · `[traced]` followed in code · `[inferred]` |
| Outcome | ready for main once the full matrix and agent journeys were clean; eight numbered findings (five high, three medium) and a group of low-severity notes for the next commit | main may move; the new rules version is not to be activated on any network until five items are fixed, and a further group is scheduled before the next phase |

The builder's own gate on the second commit: the full test suite passed (2,662 passed, 0 failed), the full set of sabotage scripts was caught after the fixes in §3, and the three end-to-end agent journeys passed [M: project record]. The project's anchor check, which verifies that every sabotage row still points at the code it edits, reports 1,399 rows at `e6b37f6` and 1,440 rows at `f6175ef`, with 0 stale in both [M: `scripts/ci/check_sabotage_anchors.py` run on each commit, 2026-12-21].

## 2. Findings as failing tests

The [review protocol](../methodology/review-protocol.md) had reviewers read code and never run it: a claim about behaviour was marked "my reading, not run" and confirmed later by a test the builder wrote. In the second review the sub-reviewers were allowed one kind of write: new test files in their own copy of the repository, each asserting what the code *should* do. No existing file was touched. The lead reviewer ran every test before relying on it.

Six reviewers wrote 24 tests in 6 files, one file per area of the diff. On the reviewed commit, **11 passed and 13 failed**; the failures fell in 5 of the 6 areas. Per-area counts are withheld because they would point to items that are still open.

[M: test files saved with the second review record; pass and fail counts as run by the lead reviewer]

Because each test asserts correct behaviour, a failure is a finding with an executable witness, and a pass is positive evidence about the part it covers. Two examples of the latter: the five proposal tests passed, confirming that the earlier proposal findings were closed; and one reviewer checked a new ordered-map iterator against the standard library's `BTreeMap` as a reference, over 5 random seeds, 11 kinds of range and sizes at the tree's split and join points, and found no difference [M: project record]. The 13 failures are not described here: each concerns an item that is still open, and the [disclosure gate](../GOVERNANCE.md#how-material-enters) holds them back.

**What changed in practice.** The review's ruling to the builder named the failing tests and asked for them to pass. The finding, the acceptance criterion and the regression test were one artefact, written by the party that did not write the code [M: project record]. This closes a gap AR-2 identifies: a regression test written by the fixer tends to use the attack it was fixing, and so is prone to masking (Proposition 2). A test written by a reviewer from the specification of the correct behaviour is a second, independent attempt [I].

**What it costs and what it does not do.** The reviewer now needs a build environment and time to run tests; this round's run times were not recorded (see question [B2](../RESEARCH_AGENDA.md#track-b-assurance-for-ai-built-software)). The reviewers are AI sessions, as is the builder, so a shared blind spot can produce a reviewer test that passes for the same wrong reason as the builder's [I]. A failing reviewer test also does not prove that its scenario is the only way to reach the defect, so the review still asks for the gap in kind, not only the instance.

## 3. Sabotage matrices decay

AR-2 treats a caught row as evidence that a named test guards a named guard. This round shows how quickly that evidence can expire. On the first full run on the new code, six scripts had a row survive, a row fail to run, or a baseline test fail [M: project record]:

| Script | What happened | Cause, in AR-2 §5.3 terms |
|---|---|---|
| `failjournal` | A new, cheap admission check refused the test's input before the full run reached the guard the row removes | **1, masked by an earlier guard**, introduced by a later change, not by the original test |
| `testapplied` | A payment to a new account now runs in order, so the test no longer reached the parallel execution path it was written to guard | **6, fixture invalidated by a later change** |
| `rcptadvance` | A baseline test still expected the previous receipt format version | Not a survivor: a stale expectation, caught by the harness's baseline step |
| `rules145` | Seven rows no longer compiled, because the handlers they edited had been removed | Rows anchored to deleted code |
| `migaddr2`, `ovf2` | One row each could no longer be reached under the new rules | Candidate equivalent rows; measured as survivors, then retired with the reason recorded |

After the fixes, all six scripts were re-run and every row was caught on the final commit [M: project record]. Six rows were retired in the round, each with a written reason: three whose tests had been deleted along with the handlers they tested, and three that the new rules made unreachable or meaningless [M: project record].

Three of the six problems (`failjournal`, `testapplied`, `rules145`) were caused by changes made for other reasons, in other parts of the code. The tests themselves had not changed. The implication for any team using breakage testing is that a matrix is a property of a commit, not of a fix: it has to be re-run on the code that will actually be merged, and a row that passed last week says nothing about today's code [I]. The project's rule that matrices are re-run on the merge candidate ([review protocol](../methodology/review-protocol.md) §8) is what caught these. How fast rows decay, and which kinds of change cause it, is now research question [B5](../RESEARCH_AGENDA.md#track-b-assurance-for-ai-built-software).

## 4. A guard that could not fail

One row in this round removed a limit on how far ahead of the chain a buffered block proposal may be. The row survived. On reading the code, the limit turned out to be true for every input [M: project record and the Apeiron commit that fixed it]. In outline:

```text
ahead  = h - 2, floored at 0            # h: the height of the proposal being buffered
near   = h <= max(current_height, ahead) + 2
```

**Proposition (the limit is vacuous).** For every height *h* and every current height *c*, `h <= max(c, h ⊖ 2) + 2`, where `⊖` is subtraction floored at 0. *Proof:* `max(c, h ⊖ 2) + 2 ≥ (h ⊖ 2) + 2 ≥ h`, since `h ⊖ 2 ≥ h − 2`. ∎ [P]

So a node kept proposals for any future height that it was sent. The fix replaced the expression with one limit against the chain's own height, passed in by the caller, so that the bound no longer depends on the value it bounds [M: Apeiron commit `a8f22cc`, now on main]. Every test had passed with the vacuous limit in place, because none sent a proposal far enough ahead to be refused.

**Why this matters for retiring rows.** In AR-2's account, a surviving row points to a weak test (causes 1 to 7 of §5.3), to redundant code that can be deleted, or to an equivalent mutant that a person must recognise and retire (Proposition 4). This survivor fits a fourth reading: the mutant *is* equivalent to the program, and the program is wrong. A reviewer who saw "removing this guard changes no test result" and retired the row as equivalent would have buried the defect. We therefore propose a rule for retiring any surviving row as equivalent [I]:

- First ask whether the guard **should** be able to refuse some input. If it should, write that input as a test. If the test fails against the unmodified code, the guard is broken and the row has found a bug.
- Only when the guard cannot be meant to refuse anything (it duplicates another check, or the input space no longer reaches it) retire the row, and record which of these it is.

A simple static signal also follows from the proof: a comparison of the form `x <= f(..., x, ...) + k`, where `f` is monotone in `x` and `k >= 0`, deserves a second look, because it is true whenever `f(..., x, ...) >= x - k` [I].

## 5. What this round adds to the public record

- **No new incident rows or case studies.** Fourteen engineering incident reports were written in this round. All fourteen are withheld under the [disclosure gate](../GOVERNANCE.md#how-material-enters), because each relates to an item that is still open on Apeiron main. The 44 reports already withheld at release 1.0 were checked again against the open items at `f6175ef`; none can be published yet [M: each report read against the second review's open items, the report's own open notes and the project's work list, 2026-12-21].
- **Updated counts.** 251 reports in all; 179 catalogued, 58 withheld, 14 out of scope ([data/incidents](../data/incidents/README.md#what-is-not-here)).
- **Open items on Apeiron main.** Five must be fixed before the new consensus-rules version is activated on any network, and a further five groups of work are scheduled before the next phase [M: project review record]. Their content is withheld until fixed.

## 6. Threats to validity

- **One project, one round.** Every figure here comes from a single review round of one codebase. The decay pattern in §3 could be specific to a round that both added rules and deleted handlers.
- **Project records.** The suite and matrix figures are taken from the builder's check-in record, not re-run for this note. The anchor counts and the diff sizes were measured for this note on the named commits.
- **Small reviewer suite.** 24 tests is a small sample; the 13 / 11 split says nothing general about how often reviewer tests fail.
- **Same kind of reviewer.** Builder and reviewers are AI sessions; independence comes from separate context and a different task (see the [review protocol](../methodology/review-protocol.md#limits-of-this-protocol)).

## 7. Checklist for other projects

- [ ] Let reviewers write new failing tests from the specification, in their own copy, and hand them to the builder as acceptance tests.
- [ ] Grade each finding by how it was shown: run, traced in code, or inferred.
- [ ] Re-run every sabotage matrix on the commit that will be merged, not on the commit where each fix was made.
- [ ] When a new early check is added, re-run the matrices of the fixes behind it: their tests may now stop at the new check.
- [ ] Before retiring a surviving row as equivalent, try to write an input the guard should refuse. If none exists, record why.
- [ ] Look twice at any bound computed from the value it bounds.

## References

- [AR-2](../papers/AR-2-breakage-testing/paper.md): Proposition 2 (masking), Proposition 4 (equivalence), §5.3 (causes of first-run survivors), §7.
- [Review protocol](../methodology/review-protocol.md), §7 and §8.
- Apeiron repository (private), commits `2e08c48`, `e6b37f6`, `a8f22cc` and `f6175ef`; `scripts/ci/check_sabotage_anchors.py`.
- Apeiron project review records of 2026-12-20 and 2026-12-21, and the builder's check-in for `f6175ef` (project-internal; process facts only).
