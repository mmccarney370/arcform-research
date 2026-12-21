# CS-09: Spend caps that forgot, and retries that could pay twice

| Field | Value |
|---|---|
| Case study | CS-09 |
| Source incidents | MCP-SPEND-SAFETY (three review rounds); background: MCP-KEYLESS |
| Component | gateway/MCP (a Model Context Protocol server through which a language-model agent spends) |
| Defect class | `PERSIST` (state that had to survive a restart or retry) |
| Severity | high (inferred: duplicate or uncapped payments) |
| Agent-specific | yes |
| Fixed in | client and server only; no consensus-rules change |
| Detected by | code review (of the earlier non-custodial MCP server) and three further review rounds |
| Guarded by | crash-injection tests against the real process, a real-node journey, and a sabotage matrix of 132 rows for the Python SDK and server and 13 for the TypeScript SDK |

## Summary

A language-model agent reaches the chain through tools. Apeiron's MCP server gives an agent tools to pay, call services, buy inference and spawn children, while the signing key stays inside the server process (MCP-KEYLESS, 2026-12-18). Its first version had the spending protections a reviewer would expect, a per-session cap and a required per-call ceiling, but they did not survive the conditions an unattended agent meets: restarts, crashes, lost replies and retries [M, report MCP-SPEND-SAFETY].

| # | Problem |
|---|---|
| 1 | The session cap lived in memory. A restart set it back to zero, along with the list of receipts. |
| 2 | A retry could pay twice. After a crash or a lost reply the client could not tell whether a payment had been made, and nothing recognised a repeated request. |
| 3 | The key was readable by the model when its host had a shell: the keystore and the password file belonged to the same operating-system user, and a child's key shared the parent's password. |
| 4 | A child's on-chain spending limit did not cover all its spending (the chain-side fix is [CS-05](CS-05-a-budget-did-not-limit-what-it-did-not-name.md)). |
| 5 | An HTTP 5xx from a proxy was read as "transaction refused", so a payment the node had accepted was dropped from the running total. |

Three review rounds then found subtler versions of the same theme. Representative findings, all fixed:

| Finding | Cause |
|---|---|
| A payment the node turned away was counted as zero, although another node could still include it. | One node's answer was treated as the chain's verdict. |
| An older copy of the ledger file, or a deleted one started again, forgot payments, so a retry paid twice. | The ledger was checked only against itself. |
| The cap reset at midnight UTC and trusted the wall clock. | Fixed windows of wall-clock time. |
| One inflated block height reported by a node emptied the cap's window permanently. | Heights were checked only for not going backwards. |
| A false height or deadline settled a live payment as zero, and a retry could pay again. | One answer was enough, and the decision was final. |

## Impact

For an autonomous agent the failure is quiet: a daily cap that resets on every restart is no cap for a process that a supervisor restarts on error, and a retry loop that cannot tell "sent" from "not sent" pays twice exactly when the network is unreliable. No human is watching the balance.

## Timeline

| Date | Event |
|---|---|
| 2026-12-18 | Non-custodial MCP server built (MCP-KEYLESS); its review lists the cap, retry and key-isolation problems. |
| 2026-12-18 | Spend-safety version built (MCP-SPEND-SAFETY). |
| 2026-12-19 | First, second and third review rounds; each finding fixed and tested the same day. |

## Root cause

The spend controls were designed as in-process checks, but the quantity they protect, "money that has left this agent", lives on the chain and outlives the process. Every defect here is a gap between the process's memory and the chain's truth: memory that does not persist, persisted records that can be rolled back, or a single node's report taken as the chain's state.

## The fix

In `sdks/python/apeiron-mcp/apeiron_mcp/` (notably `ledger.py`) at commit `e6b37f6`:

| Guard | How |
|---|---|
| Spend ledger | One fsynced, hash-chained file per key. `intent` is written before signing, `signed` (with the transaction hash) before sending, `settled` after. If the ledger is missing, altered, replaced, shared or unwritable, nothing is signed. A torn last line is dropped; any other damage is fatal, because each record is written before the step it describes. |
| Cap | Counted over a sliding window of blocks (configurable; 216,000 by default) and the time those blocks take, from the ledger and the block each payment landed in. An open call counts in full until settled. |
| Nonce anchor | Before signing, the account's nonce on the chain must be the one the ledger expects, and that nonce is the one signed. A payment lost from the ledger but not yet landed shares its nonce with the next payment, so only one of them can land. |
| Idempotency keys | Required on every call that can spend. The same key returns the first outcome; the same key with other arguments is refused; a call that signed nothing leaves its key free. |
| Unknown outcomes | Every transaction expires a fixed number of blocks after signing. Only the nonce and the signed deadline settle a payment, never a node's "refused". Writing a payment off needs extra blocks, two answers, and the elapsed time those blocks imply. |
| Height plausibility | A reported height is refused if the chain could not have reached it since the last accepted one (at most twice the protocol's pace, plus a margin). Accepting a height does not raise the next bound. |
| Key isolation | The password is read from a service-manager credential (sealed to a TPM where available); the server is packaged to run as its own user behind a socket; each child has its own folder and password. |
| Error reporting | A 5xx is "outcome unknown", not "refused"; an internal error says that money may have moved. |

## How it was verified

- **Crashes:** the real server process is killed with `SIGKILL` at three points (about to sign, just sent, waiting to confirm) during a transfer, a service call and a spawn. After a restart and a retry there is exactly one payment each time [M].
- **Every spending tool:** the same idempotency key, repeated before and after a restart, produces no further signature.
- **Real node:** a journey restarts the server after it spawns a child; the retry returns the same child. Balances and value conservation reconcile to the micro-unit. Each agent's ledger is then removed: a new ledger is refused until history is imported, after which the totals match the lost ledgers to the micro-unit [M].
- **Official MCP client:** negotiates the current protocol version, calls every tool dry and for real, and validates each result against its output schema.
- **Deliberate breakage:** 132 sabotage rows for the Python SDK and server and 13 for the TypeScript SDK; in the earlier key-boundary work, three rows initially survived because their tests accepted any refusal, and the tests were tightened to check the reason [M, report MCP-KEYLESS].

## What the defect class teaches

Six catalogue incidents are coded `PERSIST`, and five of them are agent-specific (paper AR-4, table T7), the highest agent-specific share of any class with more than two members. Agents are processes, and processes restart. Any spending control that lives only in a process is reset by the events most likely to cause overspending: crashes, timeouts and retries. Payment APIs for people solved the retry half of this long ago with idempotency keys; Stripe, for example, saves the result of the first request with a given key, returns it to retries, and errors if a retry's parameters differ. Agent wallets need the same discipline, plus a durable spend record anchored to the chain's own sequence numbers.

## Checklist for other projects

- [ ] Write a durable intent record before signing, and a signed record before sending.
- [ ] Anchor the local record to the chain (account nonce or sequence number), so a rolled-back or deleted local record cannot hide a payment.
- [ ] Require idempotency keys on every tool or API call that can spend; return the first outcome for a repeat, and refuse a repeat with different arguments.
- [ ] Treat "unknown" as its own outcome. Count an unknown payment against the cap until a deadline proves it cannot land.
- [ ] Count caps over windows defined by chain progress, not by the wall clock, and bound how fast a reported height may advance.
- [ ] Never let one node's word settle a payment as failed.
- [ ] Keep keys out of reach of the model and of any shell the model can use: separate user, sealed credential, per-child secrets.
- [ ] Test by killing the real process at each step of a payment and retrying.

## References

- Apeiron incident reports MCP-SPEND-SAFETY and MCP-KEYLESS, 2026-12-18 to 2026-12-19, project-internal.
- Apeiron source at commit `e6b37f6`: `sdks/python/apeiron-mcp/apeiron_mcp/ledger.py`, `sdks/python/apeiron-mcp/apeiron_mcp/tools.py`, `sdks/python/apeiron-mcp/apeiron_mcp/history.py`.
- Stripe, "Idempotent requests", Stripe API reference. https://docs.stripe.com/api/idempotent_requests (accessed 2026-12-21).
- Related case studies: [CS-05](CS-05-a-budget-did-not-limit-what-it-did-not-name.md), [CS-10](CS-10-ending-a-session-destroyed-the-only-key.md).
