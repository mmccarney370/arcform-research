# Roadmap

This roadmap lists research we intend to publish. The repository is a living record: see [GOVERNANCE.md](GOVERNANCE.md) for how material enters and how releases are made, and [RESEARCH_AGENDA.md](RESEARCH_AGENDA.md) for the open questions behind each item. Dates are targets, not
promises; each item ships when it meets the paper standard in
[CONTRIBUTING.md](CONTRIBUTING.md#the-standard-a-paper-must-meet), and items may
change as results come in. Progress is tracked in GitHub issues and milestones.

```mermaid
flowchart LR
    subgraph R1["Releases 1.0 to 1.3 (Dec 2026)"]
      A1[AR-1 requirements and threat model]
      A2[AR-2 breakage testing + tool]
      A3[AR-3 post-quantum keys]
      A4[AR-4 incident taxonomy + data]
      P1[RP-1 compute-denominated money]
      N1[RN-1, RN-2 review-round research notes]
    end
    subgraph R2["Quarterly release (Q1 2027)"]
      B1[RP-3 verifying a protocol-originated compute challenge]
      B2[Spend firewall evaluation vs injected-agent drain]
      B3[Channel v2 measurements]
      B4[Incident dataset update + second coder]
    end
    subgraph R3["Release 2.0 (2027)"]
      C1[RP-2 self-dealing leakage in fee and reward systems]
      C2[HTTP 402 payments without custody]
      C3[Light-client verification for agents]
      C4[Public test network and external audit results]
    end
    R1 --> R2 --> R3
```

## Quarterly release (target Q1 2027)

Research notes ship as minor releases between quarterly releases (see [GOVERNANCE.md](GOVERNANCE.md#release-cadence)), so quarterly releases are named by their target date; the version number is whatever is next when they ship. This release was planned as 1.2, then as 1.3.

| Item | Kind | What it will contain |
|---|---|---|
| **RP-3** Verifying a protocol-originated compute challenge | Paper | How much a verifier learns about a seeded matrix product from a small work budget, against a worker who skips part of the computation; competing verifiers under one deterrence model. Literature review and the first experiment are done. |
| **Spend firewall evaluation** | Paper (extends AR-1, R3 and R6) | Destination and timing limits enforced at consensus, tested against a scripted journey in which an injected agent tries to drain its funds to a new address, with a guardian that is itself an agent. |
| **Channel v2 measurements** | Paper section and data | Paying for compute bit by bit over a payment channel; hybrid post-quantum voucher verification throughput. |
| **Incident dataset update** | Data | New fixed incidents; a second independent coder and inter-rater agreement for the AR-4 taxonomy; the currently withheld incidents once their fixes land. |
| **breakage-matrix 1.1** | Tool | Scheduled re-runs, per-row timing history, and a GitHub Action. |

## Release 2.0 (target 2027)

| Item | Kind | What it will contain |
|---|---|---|
| **RP-2** Measuring self-dealing leakage in fee and reward systems | Paper | How much of a fee or reward an agent can recapture by paying itself or its siblings, measured rather than assumed. |
| **HTTP 402 payments without custody** | Paper | An x402-compatible facilitator that settles on chain with the agent's own key, tested against unmodified client libraries. |
| **Light-client verification for agents** | Paper | SDK-side verification of receipts so that an agent need not trust the node it talks to. |
| **Public test network and audit** | Report | Results of a staged public test network with independent operators and of an external security audit. |
| **Open problems Q2, Q5, Q8 from AR-1** | Papers | The threat-model questions we consider least studied, including fair free admission without identity. |

## How to influence the roadmap

Open an issue with the `roadmap` label, or comment on an existing one. Replications
and counter-examples move items up.
