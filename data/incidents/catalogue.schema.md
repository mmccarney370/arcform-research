# Incident catalogue: schema and coding scheme

File: [`catalogue.csv`](catalogue.csv) · Encoding: UTF-8, comma-separated, one header row, `\n` line endings · Rows: 179 · Licence: CC BY 4.0

Each row is one engineering incident report of the Apeiron project, coded by hand from the report's text. The reports themselves are not published; every field here is a re-statement in our own words. Paper [AR-4](../../papers/AR-4-incident-taxonomy/paper.md) describes the method and the threats to validity.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `id` | string | The report's own identifier (for example `BLOCK-SIG`, `D-8`). Two different reports share the identifier `WRK-STAKE`; they are coded `WRK-STAKE-1` (2026-12-02) and `WRK-STAKE-2` (2026-12-17). |
| `title` | string | A neutral one-line description written for this catalogue. It is not the report's own title. |
| `date` | ISO date | The date on the report. It is the date the defect was recorded or fixed, not the date the defect entered the code; the project does not record the latter. |
| `component` | enum | The part of the system where the defect lived (list below). |
| `defect_class` | enum | The primary defect class (taxonomy below). One class per row. |
| `severity` | enum | `critical`, `high`, `medium` or `low`. |
| `severity_basis` | enum | `stated` if the report states a severity, `inferred` if the coder assigned it with the rubric below. |
| `agent_specific` | `yes` / `no` | Whether the defect matters specifically because the users are autonomous software agents (criteria below). |
| `detected_by` | enum | How the defect first came to light (list below). |
| `rules_version_fixed` | integer or `none` | The consensus-rules version that carried the fix, or `none` when the fix needed no change to consensus rules (node policy, client, SDK, gateway, test or CI change). Where a report lists several versions, the last is given. |
| `has_sabotage_matrix` | `yes` / `no` | Whether the fix is guarded by at least one sabotage row: a scripted mutation that removes one guard of the fix and requires a named test to fail. |

## Components

`consensus` (consensus engine, validator set, node block intake, mempool, networking, sync and start-up), `execution` (transaction handlers and the two execution engines), `state` (state layout, identifiers, state root), `fees`, `identity/keys` (agent registration, onboarding, key storage and derivation, spawning), `spending limits`, `payments/channels` (payment and compute channels, service escrow and service registry), `compute market` (jobs, workers, audits, compute units), `verification/TEE` (result verification, enclave and GPU attestation, proof verification), `bridge`, `governance` (parameters, proposals, arbitration), `SDK/client` (SDKs, CLI and the node's client-facing read routes), `worker daemon`, `gateway/MCP` (custodial gateway and Model Context Protocol servers), `tests/CI`, `economics` (economic mechanisms not tied to one subsystem: slashing destinations, insurance, credit, revenue floors, genesis allocation).


## Defect classes

Every row has exactly one primary class. Classes are grouped into nine families for reporting.

| Family | Class | Definition |
|---|---|---|
| Authority and consent | `AUTHZ` | An action was allowed without checking that the sender had authority over the object it changed. |
| | `CONSENT` | A party's funds or obligations were bound by a transaction that party did not sign. |
| | `LIMIT` | A spending limit did not apply to a spending path or category. |
| | `BOUND` | A user-controlled value or cost had no upper bound that the user could set or rely on. |
| Verification and cryptography | `VERIFY` | An input, claim, signature, certificate, attestation or result was accepted without the check that should have established it. |
| | `CRYPTO` | Verification code parsed or checked a cryptographic object incorrectly (offsets, byte order, flags, unsound construction). |
| | `SAFETY` | A consensus safety rule was weakened: a quorum below its bound, or honest nodes made to sign conflicting votes. |
| Economic mechanism | `ECON` | A mechanism was mis-sized, unfair or lacked a penalty, without a single party gaining by dealing with itself. |
| | `SELFDEAL` | A party could profit by acting on both sides, by judging its own case, or with sybil identities. |
| State integrity | `CONSERVE` | Value was destroyed, created or left with no way out. |
| | `ROLLBACK` | A failed operation left some of its writes behind. |
| | `IDCOLL` | Two records received the same identifier, and one replaced the other. |
| | `LIFECYCLE` | A state machine allowed an invalid transition, refused a valid one, or one operation invalidated state that should have stayed valid. |
| | `PERSIST` | State that had to survive a restart or a retry was not durable, or a retry was not idempotent. |
| Determinism and arithmetic | `DETERM` | A result depended on something that differs between nodes (iteration order, time, process state). |
| | `DIVERGE` | Two implementations of one rule (for example two execution engines) disagreed. |
| | `OVERFLOW` | Unchecked arithmetic on an input could overflow and stop the process. |
| | `UNIT` | A value was read in the wrong unit, scale or time base. |
| Liveness and resources | `LIVENESS` | A node, a job, a loop or a dispute could stop or wait for ever. |
| | `RESOURCE` | Work, storage or bandwidth was consumed without a price or a bound. |
| Interfaces and dead code | `OBSERVE` | A client could not read, or was shown wrongly, state it needed to act on. |
| | `DRIFT` | Two components disagreed on an interface (fields, formats, statuses, chain id). |
| | `DEADPATH` | A mechanism could not work because a step was never written, never called or never reachable; or dead code was left in place. |
| Secrets and supply chain | `SECRET` | A key or secret was stored, derived or held in a way that exposed it or made it unrecoverable. |
| | `SUPPLY` | Exposure through dependencies or build tooling. |
| Test and CI defects | `TESTDEF` | A test or CI job did not test what it claimed (vacuous, flaky, non-gating or timing-dependent). |

## Severity rubric (for `inferred` rows)

| Severity | Rubric |
|---|---|
| critical | Anyone could steal or create money, or halt every node, without special privileges. |
| high | Loss or permanent lock of a party's funds, a consensus fork or safety weakening, or the bypass of a security control. |
| medium | Economic misbehaviour, a subsystem that could not make progress, or misleading information that could cause a loss. |
| low | Tooling, diagnostics, test reliability or cosmetic defects with no direct loss. |

## `agent_specific` criteria

`yes` when at least one holds:

1. The harm arises because no human is present to notice and correct it (an unattended loop that dies, a retry that pays twice, a cap that forgets on restart).
2. The defect sits in a mechanism that exists for agents: child agents and spawning, spending limits delegated by a parent, custodial or MCP key handling for model-driven agents, heartbeats and other actions the protocol runs for an agent.
3. An agent needs machine-readable state to act, and the defect hid or misreported it (receipts, results, fees owed, units).

`no` otherwise, including defects that would harm any user of any chain equally.

## `detected_by` values

| Value | Family | Meaning |
|---|---|---|
| `code-review` | Reading code | Review of a change or a targeted read of a handler. |
| `audit` | Reading code | A systematic inventory, trace or scan (for example every transaction type, every value-destruction path, every hash container). |
| `design-review` | Reading code | A design or gap analysis by the project (agent-readiness gap analysis, post-quantum security review, owner's design items). |
| `external-review` | Reading code | A static review from outside the build process. |
| `building` | Reading code | Found while building or fixing a nearby item, by reading the code that item touched. |
| `test` | Running tests | Found by writing or running a unit or integration test. |
| `e2e-test` | Running tests | Found by an end-to-end test against a real node. |
| `suite-failure` | Running tests | Found when the full test suite failed (typically a flaky test). |
| `live-run` | Running the system | Found by running a development network or a manual hardware run. |
| `operator` | Running the system | Reported from an operator's observation. |
| `sabotage` | Sabotage run | Found by running a sabotage matrix. No row has this value; see the paper. |

## Exclusions

The source set is 237 engineering incident reports dated 2026-11-27 to 2026-12-20. 179 are catalogued here.

*Update at release 1.3.0 (2026-12-21, Apeiron main `215ae47`):* the source set is now 256 reports. 179 are catalogued, 63 are withheld and 14 are out of scope. The 19 reports added since release 1.0 belong to consensus-rules version 145, which is on main but not yet activated, and each relates to an item that is still open. No row was added or changed.

- **44 reports (at release 1.0) are excluded under the project's disclosure policy.** A report is catalogued only if it says the defect is fixed, the fix shipped at consensus-rules version 144 or earlier (or needed no rules change), and the defect is not related to any item the project still lists as open. No further detail is given about the excluded reports.
- **14 reports are out of scope** because they do not record a defect: seven feature or design builds made at the project owner's request, one measurement report, two review documents, one aggregate test campaign, one aggregate investigation, one structural refactor whose defects have their own reports, and one development-environment maintenance item.

## Reproducing the tables

```sh
python3 summarize.py            # Markdown tables T1 to T10
python3 summarize.py --mermaid  # also the Mermaid chart blocks used in AR-4
```

`summarize.py` uses the Python standard library only and validates the enumerations above before it prints anything.
