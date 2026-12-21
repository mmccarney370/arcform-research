# Case studies: defects in an agent-economy blockchain

Ten fixed defects from the Apeiron project, each written up for people who build wallets, payment rails, spending controls or tool servers for autonomous software agents. They are drawn from the [incident catalogue](../data/incidents/README.md) and analysed in aggregate in paper [AR-4](../papers/AR-4-incident-taxonomy/paper.md).

## Index

| ID | Title | Class | Severity | Fixed in | Agent-specific |
|---|---|---|---|---|---|
| [CS-01](CS-01-unsigned-payments-in-a-proposed-block.md) | Payments in a proposed block skipped signature checks on the parallel path | `VERIFY` | critical | rules v144 | no |
| [CS-02](CS-02-spawning-a-child-took-a-strangers-account.md) | Spawning a child agent could take over a stranger's account | `CONSENT` | critical | rules v143 | yes |
| [CS-03](CS-03-a-compute-channel-paid-on-one-partys-word.md) | A compute channel paid out on one party's unsigned word | `CONSENT` | critical | rules v143 | yes |
| [CS-04](CS-04-a-top-up-voided-every-signed-payment.md) | A one-unit top-up invalidated every signed state of a payment channel | `LIFECYCLE` | high | rules v143 | yes |
| [CS-05](CS-05-a-budget-did-not-limit-what-it-did-not-name.md) | A spending budget did not limit what it did not name | `LIMIT` | high | rules v143 | yes |
| [CS-06](CS-06-any-agent-changed-chain-wide-settings.md) | Any agent could change settings for the whole chain | `AUTHZ` | high | rules v143 | no |
| [CS-07](CS-07-one-large-number-stopped-every-node.md) | One transaction with a very large number could stop every node | `OVERFLOW` | critical | no rules change | no |
| [CS-08](CS-08-failed-transactions-left-writes-behind.md) | A failed transaction left its writes behind, and a panic stopped the node | `ROLLBACK` | high | rules v144 | no |
| [CS-09](CS-09-spend-caps-that-forgot-and-retries-that-paid-twice.md) | Spend caps that forgot, and retries that could pay twice | `PERSIST` | high | client and server | yes |
| [CS-10](CS-10-ending-a-session-destroyed-the-only-key.md) | Ending a gateway session destroyed the only copy of an agent's key | `CONSERVE` | high | gateway | yes |

## How the ten were chosen

- **Eligible:** the defect is fixed; the fix shipped at consensus-rules version 144 or earlier, or needed no rules change; and the defect is unrelated to any item the project still lists as open. This is the same disclosure rule as the catalogue.
- **Selected:** among eligible incidents, those most instructive for builders of agent-facing payment infrastructure: authority and consent over keys and funds, payment channels, spending limits, execution atomicity, arithmetic safety, and client-side spend safety.
- **Coverage:** eight distinct defect classes; four of the seven critical incidents in the catalogue (CS-01, CS-02, CS-03, CS-07); AR-4 discusses the other three.

## How to read a case study

Each case study has the same sections:

| Section | What it gives you |
|---|---|
| Header table | Source incident ids, component, defect class (from the [catalogue schema](../data/incidents/catalogue.schema.md)), severity and whether it was stated or inferred, the rules version of the fix, how it was detected and what guards it now. |
| Summary | The defect in plain terms, with enough background to follow it without the Apeiron source. |
| Impact | What an attacker or an ordinary failure could do, with measured figures marked [M]. |
| Timeline | Dates only: when it was found and fixed, and any earlier related events. |
| Root cause | Why the code allowed it, stated as a general pattern. |
| The fix | What changed, in general code terms, with file paths at commit `e6b37f6` of the Apeiron repository. |
| How it was verified | The tests, and the sabotage matrix: a script that removes one guard of the fix at a time and requires a named test to fail. |
| What the defect class teaches | The general lesson, with the class's numbers from the catalogue. |
| Checklist for other projects | Items another team can apply to its own system, independent of Apeiron. |
| References | The source reports, code paths and any external sources that were fetched and checked. |

**Evidence labels.** [M] marks a figure measured in the Apeiron project and recorded in the named report. [S] marks an external source that was read and verified. [I] marks an inference. Unlabelled statements describe the code or the report directly.

**What the case studies do not include.** Sections of the source reports that list open questions, follow-ups or residual limits are left out unless their content is clearly resolved. The source reports themselves are project-internal and are not published.

## Licence

CC BY 4.0.
