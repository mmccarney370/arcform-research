# CS-05: A spending budget did not limit what it did not name

| Field | Value |
|---|---|
| Case study | CS-05 |
| Source incident | BUDGET-TOTAL; found from a client-side finding (CHILD-LIMIT) recorded in MCP-SPEND-SAFETY |
| Component | spending limits |
| Defect class | `LIMIT` |
| Severity | high (inferred with the catalogue rubric: bypass of a security control) |
| Agent-specific | yes |
| Fixed in | consensus rules v143 |
| Detected by | code review (of the MCP server's spending limits) |
| Guarded by | 4 dedicated tests plus guardian tests, and a 9-row sabotage matrix |

## Summary

Apeiron lets an agent, or the guardian of a child agent, set a budget policy: a list of spending categories (General, Compute, Staking, Networking and so on), each with a limit per period. The chain enforces the policy on what actually leaves the account. Spending in a category that the policy did **not** list had no limit at all. A parent that gave its child "General: 3 APER a day" had not limited what the child could stake or spend on inference [M, report BUDGET-TOTAL].

Three smaller defects made it worse:

- No policy had to limit the total, so per-category limits did not add up to any overall cap.
- A category could be listed twice; only the first entry was enforced, so a reader of the policy could see a limit that did not hold.
- Two categories existed that no transaction counted under, so limits on them did nothing, and that spending counted as General.

## Impact

The client-side record of the same finding (CHILD-LIMIT) states the consequence plainly: the SDK's helper for spawning a child named only `General`, while jobs count as `Compute`, staking as `Staking` and channels as `Networking`; a child "limited" to 3 APER could spend its whole balance on inference [M, report MCP-SPEND-SAFETY]. Any operator who wrote a policy by naming the categories they expected their agent to use had, in effect, left every other category unlimited.

## Timeline

| Date | Event |
|---|---|
| 2026-12-18 | Found while building spending safety into the project's MCP server: the child's limit did not cover jobs. The SDK was changed to name all categories, and the chain-side rule was left for a consensus change. |
| 2026-12-19 | The chain-side rule is changed at consensus rules v143, on the project owner's decision. |

## Root cause

The policy was an **allow-list of limits** interpreted as a **deny-list**: listing a category limited it, and not listing it meant "no limit". That default fails open. The policy format also allowed states that a reader would misinterpret (duplicate categories, categories with no traffic), so a policy could look tighter than it was.

## The fix

In `crates/apeiron-runtime/src/handlers/budget.rs` and `crates/apeiron-runtime/src/handlers/budget_enforcement.rs` at commit `e6b37f6`:

| Rule | Before | After |
|---|---|---|
| A category the policy does not name | no limit | nothing may be spent in it |
| A limit on all spending (`Total`) | did not exist | every policy must have one |
| A category named twice | accepted | refused |
| Adding a category to a policy | treated as tightening, so the agent could do it | treated as loosening, so only the guardian can |
| The two unused categories | never counted | given real traffic (data and governance spending) |

Every spend counts under its own category **and** under `Total`, and both limits must allow it. The rules apply when a policy is set and when it is updated. Both SDKs fill in `Total` as the sum of the category limits when the caller leaves it out and all periods match, and ask for it explicitly when periods differ, because limits over different periods do not add up.

The change has an operational consequence that the report records: an agent that buys inference now needs `Compute` named in its policy, even with a large General limit.

## How it was verified

- Four tests named `budget_total_*` in `crates/apeiron-runtime/tests/budget_enforcement.rs`, and the guardian tests. The first and last fail on the code before the fix.
- A sabotage matrix of nine rows (`scripts/sabotage/budgettotal.py`) removes each rule in turn; each removal must make a named test fail.

## What the defect class teaches

Only one catalogue row is coded `LIMIT`, but the lesson is central to agent wallets. A spending limit is a security control, and security controls must fail closed. An operator who delegates money to an agent writes the policy once and then stops watching; the agent may later do things the operator did not foresee. A deny-by-default policy with a mandatory total turns "I forgot a category" from an unlimited exposure into a refused transaction, which the agent can report.

The policy is enforced on value that actually leaves the account, measured from state, rather than on amounts that transactions declare. BUDGET-TOTAL makes the policy's shape fail closed as well.

## Checklist for other projects

- [ ] Default every unnamed category to zero, not to unlimited.
- [ ] Require an overall limit on every policy, enforced alongside the per-category limits.
- [ ] Refuse ambiguous policies (duplicate entries, categories with no traffic, mixed periods without an explicit total).
- [ ] Treat any change that widens what can be spent as loosening, and reserve it for the guardian or funder.
- [ ] Measure spending as value leaving the account, not as the amount a transaction declares.
- [ ] Have client SDKs build complete policies by default and explain refusals in terms the agent can act on.
- [ ] Test each spending path against a policy that does not name its category.

## References

- Apeiron incident reports BUDGET-TOTAL (2026-12-19) and MCP-SPEND-SAFETY (2026-12-18), project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-runtime/src/handlers/budget.rs`, `crates/apeiron-runtime/src/handlers/budget_enforcement.rs`, `crates/apeiron-runtime/tests/budget_enforcement.rs`.
- ERC-7715, "Request Permissions from Wallets" (Draft). https://eips.ethereum.org/EIPS/eip-7715 (accessed 2026-12-21). Permissions there are requested by type and amount and may carry an expiry rule.
- Related case studies: [CS-02](CS-02-spawning-a-child-took-a-strangers-account.md), [CS-09](CS-09-spend-caps-that-forgot-and-retries-that-paid-twice.md).
