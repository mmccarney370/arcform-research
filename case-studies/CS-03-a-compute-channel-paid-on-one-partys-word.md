# CS-03: A compute channel paid out on one party's unsigned word

| Field | Value |
|---|---|
| Case study | CS-03 |
| Source incident | CHAN-COMPUTE |
| Component | payments/channels |
| Defect class | `CONSENT` (primary); the report's seven defects also include `CONSERVE`, `LIFECYCLE` and `OVERFLOW` |
| Severity | critical (stated: theft and creation of money) |
| Agent-specific | yes |
| Fixed in | consensus rules v143 |
| Detected by | audit (an inventory of every transaction type) |
| Guarded by | 8 tests with a conservation check after each payout, and a 20-row sabotage matrix |

## Summary

A compute channel let a payer and a worker each lock a deposit, do jobs off the chain, and report to the chain what the worker had earned. The code comments said both parties signed these reports. Nothing carried a signature, and nothing checked one. Either party could close the channel on its own word [M, report CHAN-COMPUTE].

## Impact

Two defects were proven by tests on the code before the fix:

| # | What one party could do alone |
|---|---|
| 1 | A worker that had done nothing closed the channel and took the payer's whole deposit; a payer closed it for nothing after the work was done. |
| 2 | A forced close claimed more than had been deposited and was paid: a channel holding 10 APER paid out 9,990 APER that did not exist [M]. |

Five more were found by reading the rest of the transaction family while fixing these:

| # | Defect |
|---|---|
| 3 | Whoever opened a channel chose how much of the worker's money it locked; the worker was not asked. |
| 4 | A channel could be paid out while one of its results was disputed; the end of the dispute reopened it, and it paid out again. |
| 5 | A payer could dispute a result the worker never gave, and the worker lost half its deposit. |
| 6 | A forced close could be answered only once, and the closer could use up that one answer itself. |
| 7 | The dispute window had no upper limit and was added to a block height in code run every block; an overflow there would stop the process, so one channel could stop the chain. This one was found by reading, not by a run. |

## Timeline

| Date | Event |
|---|---|
| 2026-12-19 | Found by the transaction-type inventory, which reads every type and records who may send it and what it changes. |
| 2026-12-19 | Defects 3 to 7 found while fixing 1 and 2. |
| 2026-12-19 | Fixed at consensus rules v143, with the project owner's decision on the design. |

## Root cause

The channel's security model existed in comments and in the designers' heads ("both sign") but not in the message formats or the handlers. Each of the family's handlers (open, report, dispute, force-close, settle) trusted its caller, and each computed its own payout. Payouts were derived from the reported numbers rather than from what the channel actually held, which is how a 10 APER channel could pay 9,990 APER.

## The fix

All in `crates/apeiron-runtime/src/handlers/compute.rs` at commit `e6b37f6`.

1. **The worker signs the terms to open a channel**, with the last block at which they are valid. The hash of the terms is the channel's id, so one signature opens exactly one channel.
2. **Every report needs the other party's signature** over the channel id, the report number, the amount, the job count and the chain id. One function checks it for all four report kinds. Immediate settlement needs a signature made for that purpose, so an ordinary old report can never trigger it.
3. **One exception keeps funds recoverable:** a forced close may restate what the chain already holds without a new signature, so a party whose counterpart has gone can always get its money out.
4. **A channel pays out exactly its two deposits**, whatever the record says. One function pays out every way a channel can end.
5. A forced close can be answered until its window ends, each time with a later report.
6. The worker signs each result, and only a signed result can be disputed. A channel with a result under dispute is not paid out until the dispute ends.
7. The dispute window is at most 30 days.

## How it was verified

- Eight tests in the handler's test module (`chan_compute_tests`), with the chain's value-conservation check run after every payout.
- A sabotage matrix of 20 rows removes each signature check, bound and ordering rule in turn; each removal must make a named test fail.

## What the defect class teaches

Off-chain payment channels move the trust question from "did the chain see the payment?" to "did both parties sign this state?". The chain's whole job in a channel is to enforce signatures, ordering and conservation. Three lessons generalise:

- **The payout must be bounded by what the channel holds**, computed in one place, independent of what any message claims.
- **Every message that changes who gets what needs the other side's signature**, and the signed bytes must name the channel, a sequence number and the chain.
- **Unbounded user-chosen windows are an arithmetic hazard as well as a griefing hazard** (see also [CS-07](CS-07-one-large-number-stopped-every-node.md)).

Agents are expected to pay for compute in many small steps, which is the use case channels exist for; this is why the defect is coded agent-specific.

## Checklist for other projects

- [ ] Write down, per channel message type, who must sign it and what the signed bytes contain (channel id, sequence number, amounts, chain id, purpose tag).
- [ ] Check signatures in one shared function for every message type.
- [ ] Use distinct signing domains for distinct purposes (an update is not a close).
- [ ] Compute payouts from the locked deposits, in one function, and assert conservation after every payout in tests.
- [ ] Make the counterparty's consent part of opening, not only of closing.
- [ ] Do not pay out a channel while any claim on it is disputed.
- [ ] Put an upper bound on every user-chosen time window.

## References

- Apeiron incident report CHAN-COMPUTE, 2026-12-19, project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-runtime/src/handlers/compute.rs`.
- Related case studies: [CS-04](CS-04-a-top-up-voided-every-signed-payment.md), [CS-07](CS-07-one-large-number-stopped-every-node.md).
