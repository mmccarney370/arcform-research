# CS-07: One transaction with a very large number could stop every node

| Field | Value |
|---|---|
| Case study | CS-07 |
| Source incidents | OVF-2; related: SLA-OVF |
| Component | execution |
| Defect class | `OVERFLOW` |
| Severity | critical (stated, OVF-2); high (inferred, SLA-OVF) |
| Agent-specific | no |
| Fixed in | OVF-2: no consensus-rules change; SLA-OVF: consensus rules v90 |
| Detected by | test (OVF-2); found while building a related fix (SLA-OVF) |
| Guarded by | tests with the largest representable inputs, and sabotage matrices (8 rows for OVF-2) |

## Summary

Apeiron's release builds keep Rust's integer overflow checks on, so a sum or product past 64 bits stops the process with a panic instead of silently wrapping. That is the safer choice for a ledger, but it turns every unchecked operation on attacker-chosen input into a potential stop. One handler scored candidate services by `(max_payment - cost) * 10_000`. A `max_payment` above about 1.8 × 10¹⁵ μAPER, which costs the sender nothing to write, overflowed while a block was being built. Every node that ran the transaction panicked at the same place [M, report OVF-2].

SLA-OVF, found earlier, had the same shape: the end of a service-level measurement window was computed by adding a provider-chosen window length to a block height. A provider that registered the maximum window made the addition overflow the first time a claim against it was upheld, which is the very event meant to penalise it [M, report SLA-OVF].

## Impact

- OVF-2: any sender could stop every node that executed the transaction. No privileges and no funds were needed beyond the fee.
- SLA-OVF: a provider could make the claim path against itself unusable.
- OVF-2 needed no rules change because no block could contain such a transaction: the node stopped before the block was made.

## Timeline

| Date | Event |
|---|---|
| 2026-07 | An earlier sweep closed about 21 overflow sites (recorded in the OVF-2 report). It missed this one. |
| 2026-12-01 | SLA-OVF found while fixing a related SLA defect; fixed at consensus rules v90 with a saturating window-end method. |
| 2026-12-19 | OVF-2 found by a test for an unrelated feature that called a service with no price ceiling. |
| 2026-12-19 | Fixed, together with a second full sweep (about 45 expressions in 20 files). |

## Root cause

Arithmetic on values taken directly from a transaction was written as ordinary arithmetic. The earlier protection was a list of sites made by reading the code, and this site was missed. The deeper cause is a mismatch of defaults: overflow checks make overflow fatal, while transaction validation assumed inputs were "reasonable".

## The fix

1. **Every product, sum and list total in the transaction handlers was listed again**, and each one that takes a number straight from a transaction was read. About 45 expressions in 20 files now cap the result or compute in 128 bits [M]. They fall into four kinds:

   | Kind | Examples |
   |---|---|
   | A price or limit multiplied by a constant | capability calls, data feed subscriptions, standing contracts, a claim's bid |
   | A payment plus a fixed sum or a tip | cognitive loops, jobs with automatic consumption |
   | A block height plus a window the sender chose | closing a channel or a stream, cooldowns, an SLA bond with no end |
   | The total of a list | shares, splits, bids, deposits |

2. **A capped total is the maximum value, and every check it feeds refuses that value**, so saturation cannot be mistaken for a valid amount.
3. SLA-OVF: the window end is computed by one method using saturating addition (`ServiceSla::window_ended` in `crates/apeiron-core/src/types/sla.rs` at commit `e6b37f6`); a maximal window simply never ends. Later, an SLA window maximum of 30 days was also added (SLA-WIN, consensus rules v92).
4. Separately, the project made a panic inside a transaction handler a failed transaction rather than a stopped node (consensus rules v144; see [CS-08](CS-08-failed-transactions-left-writes-behind.md)). That converts this whole class from "halt" to "refused", but it is a second line of defence, not a substitute for checked arithmetic.

## How it was verified

- `ovf_2_the_largest_number_in_a_transaction_does_not_panic` sends ten transactions, each with the largest number that fits in its field.
- `ovf_2_the_largest_bid_is_discounted_without_panic`.
- Sabotage: 8 rows for OVF-2; for SLA-OVF, restoring the unchecked addition makes `sla_ovf_a_maximal_window_does_not_panic_an_upheld_claim` panic.

## What the defect class teaches

The catalogue has only two `OVERFLOW` rows, and both are critical or high. The lesson is about where the defence lives. In this case an earlier manual sweep had closed most sites and missed one. In general, a manual sweep finds the sites that exist on the day of the sweep, and a handler written later is protected only if a tool enforces the rule. Two mechanical defences exist in Rust: computing with checked or saturating operations, and the Clippy lint `arithmetic_side_effects`, which reports arithmetic operations that can have side effects such as overflow panics. The general rule applies to any language: every arithmetic operation on an input an adversary controls should be visibly bounded, and a tool, not a person, should find the ones that are not.

Agent-facing chains are not more exposed to overflow than other chains, which is why the incident is coded not agent-specific. They are, however, more exposed to its consequence: agents running unattended do not notice that the chain has stopped until their own deadlines fail.

## Checklist for other projects

- [ ] Keep overflow checks on in release builds of consensus code, and treat every panic path as a denial-of-service path.
- [ ] Use checked or saturating arithmetic, or wider integer types, for every operation on a value from a transaction.
- [ ] Put an upper bound on every user-chosen duration, count and amount where it enters the system.
- [ ] Make saturated values fail validation rather than pass as large but legal amounts.
- [ ] Enforce the rule with a linter or compiler setting on the transaction-processing code, not with a one-off manual list.
- [ ] Add a test that sends every numeric field at its maximum value.
- [ ] Contain a panic inside a transaction as a failure of that transaction (CS-08), as a second line of defence.

## References

- Apeiron incident reports OVF-2 (2026-12-19) and SLA-OVF (2026-12-01), project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-runtime/src/handlers/bandwidth_market.rs` (OVF-2 tests), `crates/apeiron-core/src/types/sla.rs`.
- Rust Clippy, `arithmetic_side_effects` lint source. https://rust.googlesource.com/rust-clippy/+/refs/heads/stable/clippy_lints/src/operators/arithmetic_side_effects.rs (accessed 2026-12-21).
- Z. Wan, D. Lo, X. Xia, L. Cai, "Bug Characteristics in Blockchain Systems: A Large-Scale Empirical Study", MSR 2017. https://ink.library.smu.edu.sg/sis_research/3695 (accessed 2026-12-21).
