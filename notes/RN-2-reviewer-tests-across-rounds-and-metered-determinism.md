# RN-2: Reviewer tests across rounds, and checking that metered execution is deterministic

| Field | Value |
|---|---|
| Note | RN-2 (research note, version 1.0) |
| Date | 2026-12-21 |
| Track | B: Assurance for AI-built software |
| Review round | The third review of consensus-rules version 145 of the Apeiron project: the five items that the previous review required before that version may be activated |
| Apeiron commits | `f6175ef` → `215ae47`; `215ae47` is now the Apeiron main branch |
| Related | [RN-1](RN-1-executable-review-findings-and-matrix-decay.md) · [AR-2](../papers/AR-2-breakage-testing/paper.md) · [review protocol](../methodology/review-protocol.md) · [incident catalogue](../data/incidents/README.md) |
| Status | Research note: a dated record of what one review round showed about method. Not peer reviewed. |

Evidence labels follow [methodology/evidence-labels.md](../methodology/evidence-labels.md). Figures marked [M: project record] come from the Apeiron project's own check-in and review records, which are not published; they are used here only for facts about process.

## Summary

1. **Reviewer tests work as a ledger from one round to the next.** The 13 tests that reviewers wrote and that failed in the previous round ([RN-1](RN-1-executable-review-findings-and-matrix-decay.md) §2) were run again on the new code: 8 now pass, 2 no longer fit because the fix took a different design from the one the test assumed, 1 still fails, and 2 were moved to the next phase by decision. The 2 that no longer fit had asserted *how* a fix would work rather than *what* it must achieve.
2. **A concurrency check for metered execution.** One reviewer test runs the same metered contract call 40 times at once on 8 threads, each on its own copy of the state, and requires every run to charge exactly what one run alone charges. It passes on both `f6175ef` and `215ae47`. The test is cheap, and it guards a hazard that parallel transaction executors make easy to introduce: per-thread metering state.
3. **Reviews of fixes keep finding defects next to them.** Of the 5 items required by the previous review, the new review judged 2 fully met and 3 met in part. It listed 7 items to fix before the rules version is tagged, 2 of them in older code that the reviewers read because it sits next to the fixes. As in RN-1, their content is withheld until fixed.

## 1. The round

| | |
|---|---|
| Diff reviewed | `f6175ef..215ae47`: 80 files, +3,280 / −477 lines, 5 commits [M: `git diff --shortstat`, `git log`] |
| Reviewers | 4 sub-reviewers by area; every reviewer test run by the lead reviewer on the project's pinned toolchain [M: project record] |
| Builder's gate | Full suite 2,691 passed, 0 failed; all 118 sabotage scripts caught every row [M: project record] |
| Sabotage anchors | 1,440 rows at `f6175ef`, 1,477 at `215ae47`, 0 stale on both [M: `scripts/ci/check_sabotage_anchors.py`, run 2026-12-21] |
| Outcome | Main may move to `215ae47`; the rules version stays untagged until 7 items are fixed, and a further list of medium items is scheduled before the next phase [M: project record] |

The builder's own matrix run again found weak tests: four rows survived on the first run although the chain code was right in each case, and the tests were strengthened until all four were caught [M: project record]. The run also exposed a harness hazard: a test was run by hand in a working copy that the matrix was using at the same time. One script's results were affected; it was re-run, and the scripts now refuse to run in a working copy that is in use [M: project record]. This is a new kind of harness fault for the list in AR-2 §5.5 (Table 6): concurrent use of the matrix's own working copy.

## 2. Reviewer tests as a ledger across rounds

In the previous round, 13 reviewer tests failed on the reviewed code and were handed to the builder as acceptance tests (RN-1 §2). In this round the reviewer ran all of them again on the new commit [M: project record]:

| Outcome at `215ae47` | Tests |
|---|---|
| Now pass | 8 |
| Fixed, but the test assumed a different design and no longer fits | 2 |
| Still fails; on the new list of items to fix | 1 |
| Still fails; moved by decision to the next phase | 2 |
| **Total** | **13** |

Two further observations [M: project record]:

- **Tests coupled to internals had to be rewritten.** The fix removed an internal counter that several reviewer tests read directly. The reviewer adapted those tests to the new code and kept both versions with the review.
- **Two tests asserted the mechanism.** One looked for a payment recorded in one particular place, and the fix recorded it, correctly, in another. The other expected a step to succeed that the fix now refuses for a sound reason. In both cases the defect was fixed and the test was wrong about how.

**What this suggests [I].** A reviewer's failing test is most durable when it asserts an outcome that any correct fix must produce, through the same entry points an agent uses (a signed transaction applied to the state), and reads no internal field. Then it can stay in the ledger from round to round, and a test that starts passing is evidence of a fix whatever design the builder chose. When a fix takes a design the test did not foresee, the reviewer, not the builder, should rewrite the test, since the builder rewriting a test that its own code fails is exactly what independent review is meant to prevent.

The ledger also gives a simple measure of review follow-through across rounds: how many of a round's failing tests pass one round later. Here it was 8 of 13, with 2 more fixed but not shown by their tests [M]. This is research question [B8](../RESEARCH_AGENDA.md#track-b-assurance-for-ai-built-software).

## 3. Checking that metered execution is deterministic

Every node must charge exactly the same fee for the same transaction, or nodes disagree on balances and the chain splits. Metered execution (gas) makes this harder in a parallel executor: the meter is state, and if it lives per thread, a worker thread could carry metering state from one transaction into the next, or two transactions on one thread could share it [I].

The Apeiron design avoids this in two ways [traced: Apeiron code at `f6175ef`, reported by the reviewer]: the meter is started and stopped around each transaction on the thread that runs it, and contract transactions are never handed to the parallel executor's worker threads.

The reviewer then measured it. The test deploys a small WebAssembly module whose exported function loops 200,000 times, applies one call with a gas limit of 50,000,000 to a copy of the state and records what the caller paid (the fee after the unused gas is refunded). It then starts 8 threads, each applying the same signed call to 5 fresh copies of the state, and requires all 40 amounts to equal the first [M: reviewer test `review_gas_meter_is_the_same_on_parallel_threads`, passing on `f6175ef` and on `215ae47`].

**What it shows and what it does not.** It shows that concurrent executions in one process do not disturb one another's metering and refunds for this contract [M]. It does not show that two different machines charge the same, or that the result holds for every contract; that rests on the structural argument above [traced] and on the project's cross-machine determinism checks, which are not reported here. Forty runs is a sample, not a proof.

**Why we think it is worth copying [I].** The test is about 50 lines, runs in seconds, needs no network, and fails loudly if anyone later moves contract execution onto the parallel path or makes the meter shared. Any chain with metered execution and a parallel executor can write the same test: one call, many threads, fresh state each, identical charge required.

## 4. What this round adds to the public record

- **No new incident rows or case studies.** Five engineering incident reports were written in this round. All five are withheld under the [disclosure gate](../GOVERNANCE.md#how-material-enters): each fix is on main, but each relates to an item that is still open, and the rules version carrying them has not shipped. The reports already withheld were checked again against the open items at `215ae47`; none can be published yet [M: each report read against the review's open items, the report's own open notes and the project's work list, 2026-12-21].
- **Updated counts.** 256 reports in all; 179 catalogued, 63 withheld, 14 out of scope ([data/incidents](../data/incidents/README.md#what-is-not-here)).
- **Open items on Apeiron main.** 7 must be fixed before the rules version is tagged; a further list of medium items is scheduled before the next phase [M: project review record].

## 5. Threats to validity

- **One project, one round,** and a 13-test ledger: the 8-of-13 figure is a description of this round, not a rate.
- **Project records.** The suite, matrix and ledger figures come from the project's check-in and review records and were not re-run for this note. The diff sizes and anchor counts were measured for this note on the named commits.
- **One contract.** The determinism test uses one contract with one loop; contracts that call host functions or other modules are covered by the structural argument, not by this measurement.

## 6. Checklist for other projects

- [ ] Keep every failing reviewer test in a ledger and run the whole ledger on each later round.
- [ ] Write reviewer tests against outcomes and public entry points; read no internal fields.
- [ ] When a fix outdates a reviewer test, have the reviewer rewrite it.
- [ ] If your executor runs transactions in parallel and meters them, add a test that runs one metered call on many threads, each on fresh state, and requires an identical charge.
- [ ] Never run anything by hand in a working copy that a sabotage run is using; make the scripts refuse it.

## References

- [RN-1](RN-1-executable-review-findings-and-matrix-decay.md), §2 (reviewer-written failing tests).
- [AR-2](../papers/AR-2-breakage-testing/paper.md), §5.5 and Table 6 (harness defects).
- Apeiron repository (private), commits `f6175ef` and `215ae47`; `scripts/ci/check_sabotage_anchors.py`.
- Apeiron project review record and builder's check-in of 2026-12-21 (project-internal; process facts only).
