# CS-02: Spawning a child agent could take over a stranger's account

| Field | Value |
|---|---|
| Case study | CS-02 |
| Source incidents | SPAWN-CONSENT (with CHILD-FLAGS); related: SPAWN-KEY, SPAWN-LIVE |
| Component | identity/keys |
| Defect class | `CONSENT` (SPAWN-CONSENT); `ROLLBACK` (SPAWN-KEY); `LIFECYCLE` (SPAWN-LIVE) |
| Severity | critical (stated); SPAWN-LIVE high (stated); SPAWN-KEY high (inferred) |
| Agent-specific | yes |
| Fixed in | consensus rules v143; SPAWN-KEY in the Python SDK (no rules change) |
| Detected by | audit (an inventory of every transaction type); code review |
| Guarded by | tests for both spawn transactions and a 15-row sabotage matrix |

## Summary

An agent can create ("spawn") a child agent, fund it, and limit what the child may spend. In Apeiron the parent named the child by its public key. Neither of the two spawn transactions asked the holder of that key to sign anything. Public keys are public, so any agent could name a stranger's key as its "child" [M, report SPAWN-CONSENT].

Two neighbouring defects completed the picture. SPAWN-KEY: the Python SDK created a child in three transactions and returned the child's only key at the end, so a failure in the second or third step lost the key and stranded the endowment. SPAWN-LIVE: a recalled, expired or suspended agent could still spawn, and a recall reached only the first generation of children.

## Impact

Proven on the code before the fix:

| Attack | Result |
|---|---|
| Independent spawn naming a funded stranger's key | the stranger's account was replaced: its balance destroyed and its nonce reset to 0, so its old signed transactions could run again |
| Guarded spawn naming the stranger's key, then a recall | the stranger's whole balance went to the attacker |
| Either one naming the key of someone not yet paid | the attacker recalled the money after it arrived |

The child was also not reliably under its parent's control: it could set its own budget unless the parent sent extra transactions to become its guardian; with a guardian it could ask to be released and was free after 7 days; one spawn type had none of the other's limits on depth and number of children; and both accepted permission lists that nothing read.

## Timeline

| Date | Event |
|---|---|
| 2026-12-18 | SPAWN-KEY found by reading the Python SDK's spawn helper while writing its TypeScript counterpart; fixed in the SDK. |
| 2026-12-19 | SPAWN-CONSENT found by an inventory that classed every transaction type. |
| 2026-12-19 | SPAWN-LIVE found in code review of the SPAWN-CONSENT fix. |
| 2026-12-19 | Both chain-side fixes ship at consensus rules v143. |

## Root cause

The spawn handlers treated "a public key" as if it were "a party who agreed". Creating an account under a key is an act that affects whoever holds the key, so it needs that holder's signature. The handlers also had two code paths for one concept (two spawn types), each with its own partial set of rules. SPAWN-KEY is the client-side mirror: a multi-step creation without atomicity, where the only secret was released last.

## The fix

All in `crates/apeiron-runtime/src/handlers/autonomy.rs` (function `create_child`) and `crates/apeiron-core/src/types/autonomy.rs` at commit `e6b37f6`, unless noted.

1. **One function creates every child.** Both spawn transactions call it.
2. **The child's key signs a consent message** that names the chain and the parent. The signature cannot be reused by another parent, on another chain, or twice.
3. **An address with money or history is refused**, even with a valid consent signature.
4. **The parent is the child's guardian from the start.** The child can change neither its budget nor its guardian and cannot ask for release. The parent may name another guardian but cannot leave the child without one.
5. **Guardian flags**, all off at first; a flag allowing the child to spawn must be set by the guardian.
6. **The same limits for both spawn types:** 3 levels deep, 16 children per parent. The endowment counts against the spawner's own budget like any spend.
7. **Recall and liveness (SPAWN-LIVE):** a recalled, expired or suspended agent cannot spawn, a recall cascades to every descendant, and a child's consent expires.
8. **Client atomicity (SPAWN-KEY):** both SDKs create the child and its budget in one batch transaction, so either both exist or neither does, and the child's key is saved before the first transaction is sent.

## How it was verified

- Seven tests in `crates/apeiron-runtime/tests/spawn.rs`, each run for both spawn transactions where it applies. The consent test and the child-budget test fail on the old chain.
- A sabotage matrix of 15 rows removes each guard in turn; each must make a named test fail.
- Three end-to-end journeys spawn a child on a real node and check what it can and cannot do.

## What the defect class teaches

The catalogue has only two `CONSENT` defects, and both are critical and agent-specific (paper AR-4, table T7). They share a pattern: a transaction names another party's key or deposit and acts on it, and the code checks that the named thing exists rather than that its owner agreed. In a chain built for agents, operations that create, fund or bind other identities are routine, so a design review should look for this pattern in every transaction that names a second party.

## Checklist for other projects

- [ ] For every transaction that names a key, account or deposit other than the sender's, ask: who must sign for this, and does the code check that signature?
- [ ] Bind consent signatures to the chain, the counter-party and a single use (a nonce or expiry), so they cannot be replayed elsewhere.
- [ ] Refuse to create an identity at an address that already holds value or history.
- [ ] Make the parent or guardian relationship exist from the first block of the child's life, not after a follow-up transaction.
- [ ] Use one code path for one concept; if two transaction types create the same kind of object, have both call one function.
- [ ] Make client-side creation atomic (one batch transaction) and persist any new secret before the first network call.
- [ ] Test the attack directly: a stranger's key, a funded address, a replayed consent.

## References

- Apeiron incident reports SPAWN-CONSENT, SPAWN-LIVE (2026-12-19) and SPAWN-KEY (2026-12-18), project-internal.
- Apeiron source at commit `e6b37f6`: `crates/apeiron-runtime/src/handlers/autonomy.rs`, `crates/apeiron-core/src/types/autonomy.rs`, `crates/apeiron-runtime/tests/spawn.rs`.
- ERC-7715, "Request Permissions from Wallets" (Draft), Ethereum Improvement Proposals. https://eips.ethereum.org/EIPS/eip-7715 (accessed 2026-12-21). An example of explicit, user-granted permissions for acting on another account's behalf.
