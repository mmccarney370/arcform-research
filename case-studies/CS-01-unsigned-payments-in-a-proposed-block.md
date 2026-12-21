# CS-01: Payments in a proposed block skipped signature checks on the parallel path

| Field | Value |
|---|---|
| Case study | CS-01 |
| Source incident | BLOCK-SIG (with ONE-GATE) |
| Component | execution |
| Defect class | `VERIFY` (primary); the second part, ONE-GATE, is `DIVERGE` |
| Severity | critical (stated in the report) |
| Agent-specific | no |
| Fixed in | consensus rules v144 |
| Detected by | code review (comparing the two execution entry points) |
| Guarded by | regression tests and a sabotage matrix |

## Summary

Apeiron executes most transaction types one by one, and runs plain payments (`Transfer`) and paid messages (`Message`) in parallel with a Block-STM engine. Signatures were checked when a transaction entered a node's mempool, and the sequential engine checked each signature again itself. The parallel engine did not: a comment said signatures had already been checked. A transaction that arrives inside a block never passes through the receiving node's mempool. So a validator whose turn it was to propose could put a payment in its block that the sender never signed, and every other node accepted the block [M, report BLOCK-SIG].

The same review found that the engines also disagreed on which transactions a block may hold (ONE-GATE): the parallel engine did not check a transaction's deadline, and a batch re-run one by one after the parallel engine gave up checked neither the deadline nor the size limits.

## Impact

- One dishonest proposer, with no majority, could move money out of any account. A test on the code before the fix moved 900 APER from a victim to a thief [M].
- If the victim's account had no public key recorded yet, the forger's key was stored as the account's own, so the account belonged to the forger from then on.
- Because of ONE-GATE, a payment past its deadline was still made; and since a fallback re-run depends on timing, one node could accept a transaction with an oversized memo that another refused. Two honest nodes could then compute different blocks.
- No public network ran the affected versions (the report says so).

## Timeline

| Date | Event |
|---|---|
| before 2026-12-20 | The defect is present on the main branch at consensus rules v143 and earlier. |
| 2026-12-20 | Found while answering a second review of a related change (CS-08). A new test replaced every handler and compared the two execution entry points; they disagreed on 27 transaction types, and reading why led to this defect. |
| 2026-12-20 | Fixed at consensus rules v144. |

## Root cause

A security check lived at one entry point (the mempool) and in one of two engines (the sequential one). The parallel engine relied on a comment stating that someone else had done the check. Every existing test of a bad signature went through the mempool or the sequential engine; none put a forged transaction directly into a block. The rule was documented and nowhere enforced on the path that mattered.

ONE-GATE had the same shape: three code paths each decided admissibility for themselves, with different lists of checks.

## The fix

1. **One gate for foreign blocks.** Before a node runs a block that it did not produce itself, one function checks the signature, the sender's address binding and the hash of every transaction. Every intake path uses it: before voting, at commit, from gossip, from batch sync and when replaying from disk (`crates/apeiron-node/src/certify.rs` at commit `e6b37f6`).
2. **One admissibility question for every engine.** A single method on the state (`may_run_now` in `crates/apeiron-runtime/src/state.rs`) answers whether a transaction may run now, covering the deadline and the size limits. All engines ask it before running a transaction.
3. **Cost measured.** Checking 1,000 signatures takes about 60 ms on 8 cores (release build, median of 15 runs) and runs once per block [M].

## How it was verified

- `a_block_with_a_payment_its_sender_did_not_sign_is_refused` builds a block containing a forged payment and requires every node path to refuse it. On the code before the fix the thief received 900 APER.
- `every_engine_refuses_the_same_transactions` requires the engines to agree on admissibility.
- Four sabotage rows remove parts of the gate one at a time; each must make a named test fail.

## What the defect class teaches

`VERIFY` defects are the largest class in the catalogue (19 of 179, 11 of them critical or high; paper AR-4, table T3). This one is typical in that the check existed; it was simply not on every path. Systems with two execution engines (a fast path and a general path) are especially exposed, because each engine gradually acquires its own copy of the rules. Comments that say "already checked" are claims, not checks.

For agent payment rails the consequence is direct: an agent that holds its own key relies entirely on the chain refusing anything that key did not sign. No spending limit, budget or monitoring in the agent can compensate for a chain that accepts an unsigned debit.

## Checklist for other projects

- [ ] List every way a transaction can reach execution (mempool, proposal, gossip, sync, replay from disk, internal scheduling) and show that each passes the same signature and admissibility gate.
- [ ] Put the gate in one function. Make every engine call it rather than restate it.
- [ ] Write at least one test that injects a forged transaction directly into a block, bypassing the mempool.
- [ ] Run a differential test that feeds the same transactions to every engine and compares outcomes, including refusals.
- [ ] Treat "checked elsewhere" comments as review findings until a test proves the claim.
- [ ] Measure the cost of re-verification per block, so performance is not used as a reason to skip it.

## References

- Apeiron incident report BLOCK-SIG (with ONE-GATE), 2026-12-20, project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-node/src/certify.rs`, `crates/apeiron-runtime/src/state.rs`, `crates/apeiron-node/src/sequencer.rs` (test).
- Y. Yang, T. Kim, B.-G. Chun, "Finding Consensus Bugs in Ethereum via Multi-transaction Differential Fuzzing", OSDI 2021. https://www.usenix.org/conference/osdi21/presentation/yang (accessed 2026-12-21). Differential testing between implementations, applied here between engines.
- Related case study: [CS-08](CS-08-failed-transactions-left-writes-behind.md).
