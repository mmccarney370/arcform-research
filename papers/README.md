# Papers

Every paper has its own folder with a README (status, abstract, how to cite), the
paper itself and a `references.md` listing every external source with its URL and
access date. Papers are versioned individually; see
[GOVERNANCE.md](../GOVERNANCE.md#versioning).

## By track

### Track A: Agent settlement and security

| ID | Title | Kind | Version | Status |
|---|---|---|---|---|
| [AR-1](AR-1-agent-native-settlement/README.md) | Settlement for Autonomous Agents: Design Requirements and an Agent-Specific Threat Model for a Layer-1 Blockchain | Lead paper | 1.0 | preprint |

Companion material: [ten case studies](../case-studies/README.md) of fixed defects in agent wallets and payment rails.

### Track B: Assurance for AI-built software

| ID | Title | Kind | Version | Status |
|---|---|---|---|---|
| [AR-2](AR-2-breakage-testing/README.md) | Breakage Testing: Proving That Each Fix Is Guarded, with Sabotage Matrices for Consensus Code | Method and experience report | 1.0 | draft |
| [AR-4](AR-4-incident-taxonomy/README.md) | Defects in an Agent-Economy Blockchain: An Empirical Taxonomy of 179 Fixed Incidents | Empirical study, open data | 1.0 | preprint |

Companion material: [`tools/breakage-matrix`](../tools/breakage-matrix/README.md), [`data/incidents`](../data/incidents/README.md), [review protocol](../methodology/review-protocol.md), research notes [RN-1](../notes/RN-1-executable-review-findings-and-matrix-decay.md) and [RN-2](../notes/RN-2-reviewer-tests-across-rounds-and-metered-determinism.md).

### Track C: Cryptography for long-lived agents

| ID | Title | Kind | Version | Status |
|---|---|---|---|---|
| [AR-3](AR-3-post-quantum-agent-keys/README.md) | Post-Quantum Keys for Long-Lived Autonomous Agents: Hybrid Signatures, Crypto-Agility and Migration on a Layer-1 Chain | Design note | 1.0 | draft |

### Track D: Compute economics

| ID | Title | Kind | Version | Status |
|---|---|---|---|---|
| [RP-1](RP-1-compute-denominated-money/README.md) | Compute-Denominated Money with In-Kind Redemption | Working paper (LaTeX + PDF) | 1.0 | draft |
| RP-3 | Verifying a Protocol-Originated Compute Challenge | Paper | | in progress |
| RP-2 | Measuring Self-Dealing Leakage in Fee and Reward Systems | Paper | | planned |

## Status lifecycle

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> evaluated: evaluation complete (hypotheses, baselines, trials, ablations)
    evaluated --> reviewed: independent adversarial review appended
    reviewed --> reviewed: errata (version bump)
```

`preprint` marks a paper released for comment that has not been peer reviewed.
No paper here has been peer reviewed yet. The full standard a paper must meet is
in [CONTRIBUTING.md](../CONTRIBUTING.md#the-standard-a-paper-must-meet).

## Numbering

`AR-n` papers were written for this repository. `RP-n` papers began as Apeiron
working papers and keep their original numbers so that existing citations resolve.
