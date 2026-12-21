# CS-08: A failed transaction left its writes behind, and a panic stopped the node

| Field | Value |
|---|---|
| Case study | CS-08 |
| Source incidents | FAIL-JOURNAL (with STATE-SHARE); earlier instances: RB-1, MOD-1, VAL-REFUSED |
| Component | execution |
| Defect class | `ROLLBACK` |
| Severity | high (stated, FAIL-JOURNAL and VAL-REFUSED); MOD-1 high and RB-1 medium (inferred) |
| Agent-specific | no |
| Fixed in | consensus rules v144 (FAIL-JOURNAL); earlier instances at v38 (RB-1), v77 (MOD-1), v143 (VAL-REFUSED) |
| Detected by | audit (FAIL-JOURNAL was found as the common cause of the three earlier incidents) |
| Guarded by | an exhaustive stop-at-every-write test, a sabotage matrix that reintroduces each earlier bug, and cross-build determinism tests |

## Summary

When an Apeiron transaction failed during execution, the chain charged its fee, advanced its nonce, and restored the sender's balance. It restored nothing else. Each handler was therefore required to finish every check before its first write, and correctness depended on every handler author remembering that rule [M, report FAIL-JOURNAL]. Three handlers did not:

| Earlier incident | Date | What the partial write did |
|---|---|---|
| RB-1 | 2026-11-27 | Failed requests consumed a per-block operation quota, so anyone could use up the quota with requests designed to fail. |
| MOD-1 | 2026-11-30 | A module call moved its payment to the module, then failed; only the caller's balance was restored, so the payment was credited twice and money was created. |
| VAL-REFUSED | 2026-12-19 | A validator's unclaimed rewards were paid out before its unstake request was checked; when the request was refused, the payment left the reward pool, the balance increase was rolled back, and the rewards were gone. |

FAIL-JOURNAL also covered four related weaknesses: an automated action (a heartbeat) that failed restored only the agent's balance; a handler that panicked stopped the node, and the same transaction would stop every node; a transaction refused before execution could still leave an empty account or a recorded key; and undoing work meant copying the whole state, which at a million accounts took about a second for one batch transaction [M].

## Impact

- Each earlier instance was a real loss: a usable denial-of-service (RB-1), money creation (MOD-1), and an honest validator losing its rewards (VAL-REFUSED, whose likely trigger was a routine refusal when too few validators were active).
- Any handler panic was a chain-wide stop, because every node runs the same transaction.
- Full-state copies were cheap to request and expensive to perform, so they were a way to slow every node.

## Timeline

| Date | Event |
|---|---|
| 2026-11-27 | RB-1 fixed at v38 by reordering one handler; a rollback harness is added for the property. |
| 2026-11-30 | MOD-1 fixed at v77 with a handler-specific undo. |
| 2026-12-19 | VAL-REFUSED found by the first whole-transaction test of the unstake operation; fixed at v143. The rollback harness had missed it. |
| 2026-12-19 | FAIL-JOURNAL opened as the common cause of all three. |
| 2026-12-20 | A second review of the change finds further defects; they are fixed in the same rules version. |
| 2026-12-20 | Ships at consensus rules v144. |

## Root cause

Atomicity was a convention, not a mechanism. "Validate before you write" is easy to state and easy to break, especially in a codebase with several hundred transaction types and handlers that call other handlers. The narrow restore (sender balance and nonce only) matched the simplest transaction, a transfer, and silently assumed every other transaction was equally simple.

## The fix

1. **A failed transaction returns to the state before its handler ran.** Then the nonce advances and the fee is charged. Heartbeats, triggers and other actions the protocol runs on an agent's behalf undo everything on failure as well.
2. **A panic inside a handler is a failure of that transaction**, with a dedicated receipt code. The fee is charged and the block continues. Debug and release builds behave the same. The receipt and the state hold a fixed code and sentence, never the panic's own text.
3. **A transaction refused before execution leaves nothing behind.**
4. **Copies share what has not changed.** The state's maps became a persistent tree whose copies share nodes; a write copies only the path to the changed entry (`crates/apeiron-core/src/state_map.rs` at commit `e6b37f6`). It is safe Rust with no new dependency and serialises to the same bytes as before.
5. **One undo mechanism.** The separate, handler-specific undo code (including MOD-1's) was removed.
6. **Second review, same version:** a panic in the parallel engine now discards the batch and re-runs it one by one, where the transaction fails like any other; and 14 debug-only assertions that would have panicked in a debug build but not in a release build now only report, so the two builds cannot reach different results.

Measured cost, release build on 8 cores, block of 1,000 transfers, median of 5, in milliseconds [M, report FAIL-JOURNAL]:

| Accounts | Copy the state | Ten batch transactions | Run 1,000 transfers |
|---|---|---|---|
| 11,000, before | 13.6 | 109.2 | 11.0 |
| 11,000, after | 0.0 | 2.1 | 11.2 |
| 1,001,000, before | 1,515.3 | 10,407.9 | 12.2 |
| 1,001,000, after | 0.0 | 2.2 | 19.5 |

The copy no longer depends on the size of the state; running plain transfers became slower, from about 12 to about 20 ms at a million accounts. That trade-off is reported in the source and is a negative result for the plain-transfer path.

## How it was verified

- **Stop at every write.** One transaction of each of 677 types is stopped at each write in turn, 6,262 stops in all, and the whole state is compared with the state before the transaction each time [M]. In 91 types the handler itself had begun to write; for the others the generated example fails its checks first, so only the writes around the handler are covered.
- **Mid-handler stops in the normal suite.** A test-only hook stops each successful transaction in the middle of its handler's writes and at the last one, reaching 213 types inside their handler, including all 93 core types [M].
- **Overwrite-everything handlers.** A further test replaces the handler of every type with one that overwrites the whole state and then fails or panics; everything is put back each time. This covers types for which no working example exists.
- **Would it have prevented the earlier bugs?** A sabotage script removes each earlier bug's own fix and runs that bug's test, with and without the new undo. With the undo in place, RB-1, MOD-1 and VAL-REFUSED are all prevented; with both removed, each comes back [M].
- **One outcome.** One block containing every type the harness can include, parallel payments and two panics is run in three processes and in both builds; all give the same state root, receipts root and state.
- **A test of the tests.** RB-1's original test had stopped exercising the failure path when the subsystem it used was switched off at genesis; a replacement test now covers it. About 100 sabotage scripts had reported success by exit code even with a row uncaught; they no longer do.

## What the defect class teaches

The catalogue codes five incidents as `ROLLBACK`, four of them critical or high (paper AR-4, table T3). The lesson is structural: once a ledger has more than a handful of transaction types, atomicity must be provided by the execution layer (a journal, a copy-on-write state, or a transactional store), not by asking each handler to validate first. The exhaustive stop-at-every-write test is a reusable method: it turns "every handler is atomic" from a review question into a property checked on every type.

Treating panics as transaction failures is the matching defence for the `OVERFLOW` class ([CS-07](CS-07-one-large-number-stopped-every-node.md)): it does not remove the bug, but it removes the chain-wide stop.

## Checklist for other projects

- [ ] Make every transaction atomic at the execution layer: on failure, restore the full pre-transaction state, then charge the fee.
- [ ] Apply the same rule to actions the protocol runs on a user's behalf (scheduled jobs, triggers, heartbeats).
- [ ] Catch panics per transaction, record a fixed failure code, and continue the block; make debug and release builds behave identically.
- [ ] Use a copy-on-write or journalled state so that rollback cost does not grow with state size; measure it.
- [ ] Test atomicity exhaustively: stop each transaction type at each write and compare the whole state.
- [ ] Keep each historical bug's test, and check periodically that it still reaches the failure path it was written for.
- [ ] Make test and sabotage scripts fail loudly when a row is not caught.

## References

- Apeiron incident reports FAIL-JOURNAL (2026-12-19, second review 2026-12-20), RB-1 (2026-11-27), MOD-1 (2026-11-30), VAL-REFUSED (2026-12-19), project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-core/src/state_map.rs`, `crates/apeiron-runtime/src/state.rs`, `crates/apeiron-runtime/src/block_stm.rs`, `crates/apeiron-runtime/tests/fail_journal.rs`.
- Y. Jia, M. Harman, "An Analysis and Survey of the Development of Mutation Testing", IEEE Transactions on Software Engineering 37(5), 649–678, 2011. https://bibbase.org/network/publication/jia-harman-ananalysisandsurveyofthedevelopmentofmutationtesting-2011 (accessed 2026-12-21). Background for the sabotage-matrix method.
