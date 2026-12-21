# CS-04: A one-unit top-up invalidated every signed state of a payment channel

| Field | Value |
|---|---|
| Case study | CS-04 |
| Source incident | CHAN-TOPUP |
| Component | payments/channels |
| Defect class | `LIFECYCLE` (one operation invalidated state that had to stay valid) |
| Severity | high (stated) |
| Agent-specific | yes |
| Fixed in | consensus rules v143 |
| Detected by | test (writing the first whole-transaction test of the top-up operation) |
| Guarded by | 4 whole-transaction tests and a 5-row sabotage matrix |

## Summary

In a payment channel the payer locks a deposit and signs, off the chain, a new state for each payment: the payer's balance and the payee's balance. The payee keeps the newest state and can submit it to the chain to be paid. The chain required that the two balances in a submitted state add up to **exactly** the amount the channel held. A separate operation, the top-up, adds money to a channel. After any top-up, even of 1 μAPER (one millionth of a token), the sum no longer matched, and every state signed before the top-up was refused with "balances must sum to deposit" [M, report CHAN-TOPUP].

## Impact

- The payee could no longer settle the payments it had already received in signed form. The payer could then offer to sign a new state for less.
- Either party could top up, so either could do this to the other.
- When the payee topped up, its money was added to the payer's side of the channel, so the payee lost that amount as well.
- The defect turned a convenience operation into a way to void the counterparty's evidence at a cost of one micro-unit.

## Timeline

| Date | Event |
|---|---|
| 2026-12-19 | Found while writing the first test that submits a real top-up transaction and then settles the channel (part of a project-wide effort to give every transaction type a whole-transaction test). |
| 2026-12-19 | Fixed at consensus rules v143. |

## Root cause

Two operations held different implicit models of a channel. Settlement modelled a state as a complete partition of a fixed total. The top-up treated the total as variable. Each was correct alone; together they made old states invalid. Nothing stated the invariant that a signed state must remain redeemable after any operation that the signer did not take part in.

Unit tests of each operation passed. The defect appeared only when a test ran the operations in sequence as whole transactions.

## The fix

In `crates/apeiron-runtime/src/handlers/channel.rs` at commit `e6b37f6`:

1. **A state settles what the payee has earned; the rest of the channel belongs to the payer**, who is the only party that puts money in.
2. For a forced close or a dispute, the two balances in a state may add up to **less** than the channel holds, never more. The payer receives the channel total minus the payee's balance.
3. **Only the payer can top up.**
4. A cooperative close, which both sides sign at the moment of settlement, still requires the exact sum. If a top-up arrives in between, they sign again or the payee uses the forced close.

## How it was verified

- `crates/apeiron-runtime/tests/channel_top_up.rs`: four whole-transaction tests. Three fail on the code before the fix; the fourth checks that a state still cannot claim more than the channel holds.
- A sabotage matrix of five rows: restore the exact-sum rule; let a state claim more than the total; lose the top-up at close; lose the top-up in a dispute; let the payee top up. Each must make a named test fail.

## What the defect class teaches

`LIFECYCLE` defects (13 of 179 in the catalogue) arise where one operation changes state that another operation's validity depends on. Signed off-chain states are a special case: they are promises made at one moment and redeemed at another, so any on-chain operation in between must preserve their meaning. For agents that pay per request through channels, a voided state means unpaid work with no human available to renegotiate.

The test that found it is also instructive. The handler-level tests were correct; the defect lived in the composition. A rule of thumb from this project: every transaction type needs at least one test that sends it as a real signed transaction, in sequence with the operations around it, and then checks balances and conservation.

## Checklist for other projects

- [ ] State the redemption invariant explicitly: a state signed by a party remains redeemable for what it says, whatever operations the other party performs afterwards.
- [ ] For each operation that changes a channel (open, top up, update, dispute, close), test it in sequence with settlement of an older state.
- [ ] Settle by "what the payee is owed" and give the remainder to the funder, rather than requiring an exact partition of a total that can change.
- [ ] Restrict who may add funds, and credit added funds to the party who added them.
- [ ] Never let a submitted state claim more than the channel holds.
- [ ] Keep at least one whole-transaction test per channel operation.

## References

- Apeiron incident report CHAN-TOPUP, 2026-12-19, project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-runtime/src/handlers/channel.rs`, `crates/apeiron-runtime/tests/channel_top_up.rs`.
- Related case study: [CS-03](CS-03-a-compute-channel-paid-on-one-partys-word.md).
