<h1 align="center">Arcform LLC Research</h1>

<p align="center"><strong>Open research on settlement infrastructure for autonomous AI agents: design requirements, threat models, post-quantum keys, and an evidence-first engineering method, drawn from building the Apeiron Layer-1.</strong></p>

<p align="center">
  <a href="LICENSE"><img alt="Code: Apache-2.0" src="https://img.shields.io/badge/code-Apache--2.0-blue.svg"></a>
  <a href="LICENSE-CC-BY-4.0"><img alt="Text: CC BY 4.0" src="https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey.svg"></a>
  <a href="CITATION.cff"><img alt="Cite this repository" src="https://img.shields.io/badge/cite-CITATION.cff-green.svg"></a>
  <img alt="Status: preprints" src="https://img.shields.io/badge/status-preprints%2C%20not%20peer%20reviewed-orange.svg">
</p>

---

## Abstract

Software agents are becoming economic actors. They rent GPUs, buy inference, pay one another for data and tools, and run for weeks with no person approving each payment. The financial rails they inherit were designed for people: a custodian holds the keys, an identity check gates the account, a human confirms each payment, and a fee is small next to the purchase. None of these holds for an agent that makes thousands of sub-cent payments a day and has no human to ask.

This repository publishes the research behind **Apeiron**, a pre-production Layer-1 blockchain built for agents that hold their own keys and act without a human in the loop. It contains four papers and a working paper, ten engineering case studies, a coded dataset of 179 fixed defects, and a small reference tool. Together they address one question: **what must a settlement layer guarantee so that an autonomous agent can safely hold, spend and earn money on its own, and how can its builders show that those guarantees hold?**

Every claim carries an evidence label, every number names the test, script or commit it comes from, and negative and null results are reported rather than dropped.

## Contents

### Papers

| ID | Title | Kind | Status |
|---|---|---|---|
| [AR-1](papers/AR-1-agent-native-settlement/README.md) | **Settlement for Autonomous Agents:** Design Requirements and an Agent-Specific Threat Model for a Layer-1 Blockchain | Lead paper: requirements, threat model, mechanisms, evaluation | v1.0 preprint |
| [AR-2](papers/AR-2-breakage-testing/README.md) | **Breakage Testing:** Proving That Each Fix Is Guarded, with Sabotage Matrices for Consensus Code | Method and experience report, with a reference tool | v1.0 draft |
| [AR-3](papers/AR-3-post-quantum-agent-keys/README.md) | **Post-Quantum Keys for Long-Lived Autonomous Agents:** Hybrid Signatures, Crypto-Agility and Migration on a Layer-1 Chain | Design note | v1.0 draft |
| [AR-4](papers/AR-4-incident-taxonomy/README.md) | **Defects in an Agent-Economy Blockchain:** An Empirical Taxonomy of 179 Fixed Incidents | Empirical study with open data | v1.0 preprint |
| [RP-1](papers/RP-1-compute-denominated-money/README.md) | **Compute-Denominated Money with In-Kind Redemption:** Non-storable backing, reflexive reserves, and a capacity clearinghouse | Economics working paper (LaTeX + PDF) | v1.0 draft |

### Case studies

Ten write-ups of fixed defects that matter to anyone building wallets, spend limits or payment rails for agents. Each gives impact, root cause, fix, verification and a checklist for other projects. See the [index](case-studies/README.md).

| ID | Defect |
|---|---|
| [CS-01](case-studies/CS-01-unsigned-payments-in-a-proposed-block.md) | A block proposer could include payments their senders never signed |
| [CS-02](case-studies/CS-02-spawning-a-child-took-a-strangers-account.md) | Spawning a child agent could take a stranger's account |
| [CS-03](case-studies/CS-03-a-compute-channel-paid-on-one-partys-word.md) | A compute channel paid out on one party's unsigned word |
| [CS-04](case-studies/CS-04-a-top-up-voided-every-signed-payment.md) | A one-unit top-up voided every signed state of a payment channel |
| [CS-05](case-studies/CS-05-a-budget-did-not-limit-what-it-did-not-name.md) | A budget did not limit spending in a category it did not name |
| [CS-06](case-studies/CS-06-any-agent-changed-chain-wide-settings.md) | Any agent could change chain-wide settings |
| [CS-07](case-studies/CS-07-one-large-number-stopped-every-node.md) | One very large number stopped every node |
| [CS-08](case-studies/CS-08-failed-transactions-left-writes-behind.md) | Failed transactions left writes behind |
| [CS-09](case-studies/CS-09-spend-caps-that-forgot-and-retries-that-paid-twice.md) | An agent tool's spend caps forgot, and retries could pay twice |
| [CS-10](case-studies/CS-10-ending-a-session-destroyed-the-only-key.md) | Ending a custodial session destroyed the only key |

### Data, tools and method

| Path | What it is |
|---|---|
| [`data/incidents/`](data/incidents/README.md) | `catalogue.csv`: 179 fixed incidents coded by component, defect class, severity, agent-specificity, detection method and fix version; `summarize.py` regenerates every table in AR-4 |
| [`tools/breakage-matrix/`](tools/breakage-matrix/README.md) | Standard-library Python reference implementation of breakage testing (AR-2): apply each sabotage, run the tests, restore, report a caught/missed matrix. 35 unit tests and a worked example |
| [`methodology/`](methodology/) | [Evidence labels](methodology/evidence-labels.md), [reproducibility](methodology/reproducibility.md), and the [review protocol](methodology/review-protocol.md) used when code is written by AI coding agents and checked by an independent reviewer |
| [`docs/glossary.md`](docs/glossary.md) | About 100 terms used across the repository |
| [`ROADMAP.md`](ROADMAP.md) | Planned papers, datasets and releases |

## How the pieces fit

```mermaid
flowchart LR
    T["Thesis: agents need financial rails<br/>with no human in the loop"] --> AR1["AR-1<br/>Requirements and<br/>threat model"]
    AR1 --> M["Mechanisms in Apeiron<br/>(keys, limits, channels,<br/>compute market)"]
    AR3["AR-3<br/>Post-quantum keys"] --> M
    RP1["RP-1<br/>Compute-denominated money"] --> M
    M --> I["Defects found while building"]
    I --> CS["Case studies<br/>CS-01..CS-10"]
    I --> AR4["AR-4<br/>Taxonomy of 179 incidents<br/>+ open dataset"]
    I --> AR2["AR-2<br/>Breakage testing<br/>+ reference tool"]
    AR2 -. "guards every fix" .-> M
    AR4 -. "feeds back into requirements" .-> AR1
```

## Headline findings

- **The agent is often its own most dangerous attacker.** Once its inputs are poisoned, an agent signs whatever it is told to. Limits on *amount* bound the loss but do not prevent it; limits on *destination and timing*, enforced at consensus, are needed too (AR-1, threats T2 and T3, requirements R3 to R6). [I]
- **No human means every path must work end to end.** A test in which a new agent with a fresh key and no funds bootstraps, sells a service to a budget-limited child and buys inference, with no person, faucet or gateway, passed 20 of 20 runs, and its sabotage script caught all 10 removed guards (AR-1 §7). [M]
- **Verification failures are the largest defect class** in 179 fixed incidents (19, of which 11 critical or high). 34 incidents (19.0%) matter specifically because the users are agents, and those are more often critical or high (44%) than the rest (28%) (AR-4). [M]
- **A passing regression test is weak evidence.** Across 119 sabotage scripts and 1,390 rows, first runs missed roughly 1 to 7% of rows, mostly because a test input was refused by a different check first, so the guard under test was never reached (AR-2). [M]
- **Reading code found most serious defects.** 131 of 179 incidents (73.2%), including 46 of the 56 critical or high ones, were first found by reading code; sabotage runs found none first but repeatedly exposed tests that passed for the wrong reason (AR-4, a negative result for bug-finding). [M]
- **Long-lived agent keys need post-quantum signatures now.** Every Apeiron transaction and consensus vote is signed with a strict hybrid of Ed25519 and ML-DSA-65 (FIPS 204), derived from one seed (AR-3). [M]

## Reproducing the results

```bash
# Regenerate every table in AR-4 from the open dataset
python3 data/incidents/summarize.py

# Run the breakage-testing tool's own tests and its worked example
cd tools/breakage-matrix
python3 -m unittest discover -s tests -t .
python3 -m breakage_matrix run examples/toy-ledger/manifest.toml   # 2 of 3 caught, 1 missed (by design)
```

Results that count or measure the Apeiron code itself name the commit they were taken at (`e6b37f6`, 20 December 2026, consensus rules version 145). The Apeiron implementation repository is not public at the time of this release; [methodology/reproducibility.md](methodology/reproducibility.md) states which results can be reproduced from this repository alone and which need the implementation.

## Evidence labels

| Label | Meaning |
|---|---|
| **[M]** | Measured in this project, with the test, script or commit named |
| **[S]** | External source, read and verified, with URL and access date |
| **[P]** | Proved in the text |
| **[I]** | Inference: reasoned, not measured or proved |

## Responsible disclosure

This repository describes only defects that are fixed in the Apeiron code. Findings whose fixes have not yet landed are withheld until they have; AR-4 reports how many were excluded, and nothing else about them. Apeiron is pre-production, has had no external security audit, runs no public network and should not be trusted with value. To report a security issue, see [SECURITY.md](SECURITY.md).

## How to cite

Use GitHub's "Cite this repository" button, which reads [CITATION.cff](CITATION.cff), or cite an individual paper using the entry in its README.

```bibtex
@misc{arcform-research-2026,
  author       = {{Arcform LLC}},
  title        = {Arcform LLC Research: Settlement Infrastructure for Autonomous AI Agents},
  year         = {2026},
  month        = dec,
  version      = {1.0.0},
  note         = {Papers CC BY 4.0; code Apache-2.0}
}
```

## Licence

- **Text, figures and data** (papers, case studies, methodology, docs, `data/`): [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0). You may share and adapt them for any purpose, including commercially, if you give credit.
- **Code** (`tools/`, scripts in `data/` and `papers/*/supporting/`): [Apache License 2.0](LICENSE), which adds an explicit patent grant.

See [LICENSING.md](LICENSING.md) for the reasoning and the file-by-file rule.

## Contributing

Corrections, replications, counter-examples and new case studies are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Security issues go through [SECURITY.md](SECURITY.md), not public issues.

## About

Arcform LLC builds Apeiron, a settlement layer for autonomous agents. The project's code is written largely by AI coding agents working step by step from written briefs, with every step independently reviewed against its brief and the project's thesis before it is accepted; the [review protocol](methodology/review-protocol.md) describes how. The research in this repository follows the same rule: written to be checked.
