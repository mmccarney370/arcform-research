# CS-06: Any agent could change settings for the whole chain

| Field | Value |
|---|---|
| Case study | CS-06 |
| Source incidents | PARAM-AUTH; related: GOV-APPLY |
| Component | governance |
| Defect class | `AUTHZ` (PARAM-AUTH); `LIFECYCLE` (GOV-APPLY) |
| Severity | high (stated, PARAM-AUTH); medium (stated, GOV-APPLY) |
| Agent-specific | no |
| Fixed in | consensus rules v143 |
| Detected by | audit (inventory of every transaction type); GOV-APPLY by code review of the PARAM-AUTH fix |
| Guarded by | tests that compare every setting, and a 10-row sabotage matrix |

## Summary

Seven transaction types changed something for every user of the chain: economic parameters, whether a token sale or a bonding curve was active, the stake that workers must post, and the parameters of a disabled consensus feature. Each checked only that the sender owned the agent it named. None asked whether the sender had any authority over the chain [M, report PARAM-AUTH].

| Transaction kind | Who could send it | What it changed |
|---|---|---|
| Fee-absorption parameters | any agent | the limits of the absorbed fee share and how fast the compute-unit price may move; setting the last to 0 froze the price |
| Start or end a token sale | any agent | started or ended the sale |
| Start or pause a bonding curve | any agent | started the curve at any price, or stopped it |
| Worker stake adjustment | any agent | up to three times, or half, the stake workers must post |
| Parameters of a disabled consensus feature | any one validator | parameters of a feature that is switched off |

Reviewing the fix found a second defect in the governance path itself (GOV-APPLY): a vote for a parameter that does not exist passed, was marked executed and changed nothing, so a spelling mistake looked like success; and a passed proposal that could not be applied stayed "passed", could be re-sent for ever, and never returned its deposit.

## Impact

Any agent could freeze the compute-unit price, start a bonding curve at a price of its choosing, or move the stake requirement for every worker. In an economy of autonomous agents, many of which act on prices and requirements read from the chain, a single unauthorised change propagates to every agent that reads it.

## Timeline

| Date | Event |
|---|---|
| 2026-12-19 | PARAM-AUTH found by the inventory of transaction types, which records for every type who may send it and what it changes. |
| 2026-12-19 | GOV-APPLY found in code review of the PARAM-AUTH fix. |
| 2026-12-19 | Both fixed at consensus rules v143. |

## Root cause

Authorisation was checked at the wrong level. The handlers asked "does the sender own the agent named in this transaction?", which is the right question for actions on that agent's own state, and the wrong one for actions on shared state. The transaction types had been added over time as administrative conveniences; there was no single list of "chain-wide" operations and no rule that such operations must go through governance.

GOV-APPLY's root cause is the absence of a closed list: the governance path accepted any parameter name and applied it directly to live state.

## The fix

In `crates/apeiron-runtime/src/handlers/governance.rs` at commit `e6b37f6`:

1. **All seven transaction types are refused**, with a refusal that says what to do instead. A passed parameter-change proposal is the only way to change these settings.
2. **Each parameter has an allowed range**, checked when the proposal is made and again when it is applied. Values that would freeze a mechanism (a rate-of-change limit of 0) are refused, so not even a vote can freeze the price.
3. **One list of every parameter a vote can set** (GOV-APPLY). A proposal naming anything else is refused when it is made.
4. **A proposal is applied to a copy of the state**, which replaces the live state only if the whole proposal applied. Otherwise the proposal is marked failed once, and its deposit is returned.
5. The transaction types themselves still exist, because removing a type is the owner's decision; they now only refuse.

## How it was verified

- `param_auth_no_one_sender_changes_the_whole_chain` sends all seven as an agent that is also a validator, then compares every setting with its value before. It fails on the old chain.
- `param_auth_a_passed_proposal_sets_one_thing` sets each parameter by proposal, refuses a value out of range, and checks that nothing else moved.
- A sabotage matrix of 10 rows (`scripts/sabotage/paramauth.py`), which also carries the GOV-APPLY rows.

## What the defect class teaches

`AUTHZ` defects are rare in the catalogue (3 of 179) but every one is critical or high. All three come from the same confusion between "this sender exists" or "this sender owns something" and "this sender may do this". The inventory that found PARAM-AUTH is the useful method: one row per transaction type, with columns for who may send it, what it reads, what it writes, and whose state it changes. Both critical-severity incidents that the catalogue codes as found by audit (CS-02 and CS-03) came from the same inventory pass.

## Checklist for other projects

- [ ] Keep a machine-readable inventory of every transaction type with: who may send it, whose state it writes, and whether the effect is local or chain-wide.
- [ ] Route every chain-wide change through one governance path; refuse the change everywhere else.
- [ ] Keep a closed list of governable parameters, each with a range, checked at proposal time and at application time.
- [ ] Refuse values that disable a safety mechanism, even through governance, unless disabling it is a deliberate, separately reviewed option.
- [ ] Apply proposals atomically and give failed proposals a terminal state.
- [ ] Test that no single sender, including a validator, can change any chain-wide value outside governance, by comparing every setting before and after.

## References

- Apeiron incident reports PARAM-AUTH and GOV-APPLY, 2026-12-19, project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-runtime/src/handlers/governance.rs`.
- X. Yi, D. Wu, L. Jiang, Y. Fang, K. Zhang, W. Zhang, "An Empirical Study of Blockchain System Vulnerabilities: Modules, Types, and Patterns", ESEC/FSE 2022. https://arxiv.org/abs/2110.12162v2 (accessed 2026-12-21).
