# CS-10: Ending a gateway session destroyed the only copy of an agent's key

| Field | Value |
|---|---|
| Case study | CS-10 |
| Source incidents | GW-END-FUNDS, then GW-END-HOLDINGS (with its addendum) |
| Component | gateway/MCP (a custodial gateway that generates and holds agents' keys) |
| Defect class | `CONSERVE` (value made unrecoverable) |
| Severity | high (inferred, both) |
| Agent-specific | yes |
| Fixed in | gateway and a read-only node route; no consensus-rules change |
| Detected by | code review (GW-END-FUNDS, while sealing the gateway's key storage); found while fixing it (GW-END-HOLDINGS) |
| Guarded by | handler tests against a stand-in node, holdings tests through the production entry point, and a 29-row sabotage matrix |

## Summary

Apeiron's gateway offers a custodial path for agents that cannot hold keys themselves: it generates the agent's signing key and keeps the only copy. A single authenticated call ended a session, and ending a session deleted the key, unconditionally. The reply said "Your on-chain agent identity persists." The identity did persist; nothing could ever sign for it again [M, report GW-END-FUNDS].

The first fix refused to end a session while the agent's liquid balance was above zero. Building it showed the second defect: the balance is one store of value among many. An agent with an empty account could still hold a worker's stake and accrued earnings, a validator's stake, a delegation or an unbonding in progress, an escrow, a payment channel, a job in flight, a bond, collateral, compute units, non-native tokens, pool shares, or a live worker registration. The chain had no way to answer "what still names this address?" [M, report GW-END-HOLDINGS].

## Impact

- One API call, or one bug in a client's clean-up path, destroyed everything the agent held.
- After the first fix, the same loss remained for every form of value other than the liquid balance.
- For an agent, clean-up code runs unattended (on shutdown, on error, on a schedule), so a destructive call reached through clean-up is a likely path, not an edge case.

## Timeline

| Date | Event |
|---|---|
| 2026-12-04 | GW-END-FUNDS found while reading what the gateway does with custodial keys, during work to encrypt them at rest. Fixed for the liquid balance. |
| 2026-12-04 | GW-END-HOLDINGS opened from the first fix's own list of what it did not cover; fixed the same day. |
| 2026-12-05 | Addendum: a validator's unpaid share of the fee pool is added to its holdings. |

## Root cause

A destructive, irreversible operation (deleting the only key) was guarded by nothing, and then by a partial predicate (balance is zero). The partial predicate was chosen because it was the one the node could answer; the question that mattered ("is there anything at all this key could still claim?") had no answer anywhere in the system. The project's value-conservation check already enumerated every store of value, but it summed each store without saying whose value it was.

## The fix

1. **Refuse unless confirmed empty.** The gateway asks the node and ends a session only on a full answer saying the address holds nothing. A held balance returns HTTP 409 naming the amount; a node that cannot be reached, or an answer without the expected fields, returns HTTP 502. An unanswered question is not a zero.
2. **A holdings walk** (`crates/apeiron-runtime/src/holdings.rs` at commit `e6b37f6`) visits every store that the conservation walk sums, with the same filters, and names the parties of each record: 85 owned stores plus compute-unit balances, stakes, bonds, token balances, per-holder views of pooled stakes and live worker registrations. Twenty-two protocol pools are listed by name as having no individual owner [M].
3. **An upper bound by design.** A record's whole value is listed for every party it names: both the payer and the payee of an escrow see it, because either may receive it. A false "still held" keeps a key; a false "empty" destroys one.
4. **A read-only node route** returns the account, the height, an `empty` flag and one line per store (store, unit, records, amount).
5. **Addendum:** each validator's holdings include its unpaid share of the validator fee pool, computed exactly as a settlement would pay it now.

## How it was verified

- **Completeness by construction.** For every conservation store that is not a named protocol pool, the value the holdings walk attributes must equal the conservation component exactly, and no record may be left without a party. The comparison runs inside the conservation snapshot used by the runtime's unit tests, so every existing test that takes a snapshot also checks the holdings walk. A store added to the conservation walk and not to the holdings walk fails the first test that puts money in it [M].
- **Production-path tests:** an address nothing names is empty; an empty account with a worker is not; a throughput stake; tokens listed in their own unit.
- **Gateway tests:** four kinds of holding refuse the end; six kinds of non-confirming answer keep the key; `empty: true` alongside a listed holding refuses; only a full, empty answer ends the session (`gw_end_holdings_a_session_named_by_anything_cannot_be_ended` in `crates/apeiron-gateway/src/lib.rs`).
- **Sabotage:** 29 of 29 rows caught. The first run caught 27 of 29. One survivor was real: no test covered a stake held by agent id alone, so a validator-stake test was added. The other row was removed because its target test took a snapshot only while the stake was zero [M]. This is one of the clearest cases in the catalogue of a sabotage matrix finding a gap in a test suite after the code was already correct.

## What the defect class teaches

`CONSERVE` defects (11 in the catalogue, 3 of them agent-specific) are usually found by a conservation invariant: every debit must have a credit. This case adds a second use of the same invariant: if a system can enumerate every store of value for conservation, it can also answer "who owns what" by the same walk, and that answer can gate irreversible operations. Reusing the conservation walk, rather than writing a second list, is what made the holdings check complete.

For agent infrastructure in general: any operation that destroys the last means of control over an account (deleting a key, revoking the last signer, closing the last session) should require proof that nothing remains to control, and should fail closed when that proof is unavailable.

## Checklist for other projects

- [ ] Identify every operation that removes the last way to sign for an account, and gate each one.
- [ ] Gate on "holds nothing at all", not on "liquid balance is zero".
- [ ] Derive the holdings check from the same enumeration of value stores that the conservation check uses, and test that the two agree exactly.
- [ ] Over-report holdings when ownership is ambiguous; a false "held" is recoverable, a false "empty" is not.
- [ ] Treat an unreachable or incomplete answer as "not empty".
- [ ] Prefer designs in which the service never holds the only copy of a user's key; where custody is unavoidable, make deletion the last step of a checked procedure.
- [ ] Run a sabotage matrix on the gate itself; a surviving row points to an untested store.

## References

- Apeiron incident reports GW-END-FUNDS and GW-END-HOLDINGS, 2026-12-04 (addendum 2026-12-05), project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-runtime/src/holdings.rs`, `crates/apeiron-gateway/src/lib.rs`.
- Related case study: [CS-09](CS-09-spend-caps-that-forgot-and-retries-that-paid-twice.md) (the non-custodial MCP path).
