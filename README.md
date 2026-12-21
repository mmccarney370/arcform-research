<h1 align="center">Arcform LLC Research</h1>

<p align="center"><strong>Open, evidence-first research on the financial infrastructure autonomous AI agents need: how an agent can hold, spend and earn money on its own, safely, with no human in the loop, and how the people building that infrastructure can prove it works.</strong></p>

<p align="center">
  <img alt="Living repository" src="https://img.shields.io/badge/living%20repository-v1.3.0-brightgreen.svg">
  <a href="LICENSE"><img alt="Code: Apache-2.0" src="https://img.shields.io/badge/code-Apache--2.0-blue.svg"></a>
  <a href="LICENSE-CC-BY-4.0"><img alt="Text: CC BY 4.0" src="https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey.svg"></a>
  <a href="CITATION.cff"><img alt="Cite this repository" src="https://img.shields.io/badge/cite-CITATION.cff-green.svg"></a>
  <img alt="Status: preprints" src="https://img.shields.io/badge/papers-preprints%2C%20not%20peer%20reviewed-orange.svg">
</p>

<p align="center">
  <a href="#why-this-research-matters">Why it matters</a> ·
  <a href="#what-we-found">What we found</a> ·
  <a href="#research-tracks">Research tracks</a> ·
  <a href="#a-living-repository">Living repository</a> ·
  <a href="docs/reading-guide.md">Reading guide</a> ·
  <a href="RESEARCH_AGENDA.md">Open questions</a> ·
  <a href="#how-to-cite">Cite</a>
</p>

---

## In one paragraph

Software agents are becoming economic actors. They rent GPUs, buy inference, pay one another for data and tools, and run for weeks with no person approving each payment. The rails they inherit were designed for people: a custodian holds the keys, an identity check gates the account, a human confirms each payment, and a fee is small next to the purchase. None of that holds for an agent making thousands of sub-cent payments a day with nobody to ask. Arcform LLC is building **Apeiron**, a Layer-1 settlement network for agents that hold their own keys, and this repository publishes everything we learn doing it: the requirements, the threat model, the mechanisms, the defects we found in our own code, and the method we use to prove each fix holds. It is a **living repository**: it grows with every release, and every finding enters it once its fix has landed.

## Why this research matters

Agent frameworks, model providers and payment companies are all shipping ways for agents to pay. Most of them keep a custodian or a human somewhere in the money path. That is a reasonable first step, but it leaves three questions open that this repository works on directly.

1. **What happens when the agent itself is the attacker?** An agent whose inputs are poisoned, by prompt injection or a malicious tool result, signs whatever it is told to sign. Its keys are not stolen; its judgement is. Most wallet security assumes the key-holder means well. We build the threat model the other way round (AR-1), and derive requirements, such as limits on *where* and *when* money may go and not only *how much*, that hold even when the agent's reasoning does not. [I]
2. **Can an agent start and run with no human at all?** Not "with fewer approvals", but with none: create a key, get started with no funds, earn, pay, buy compute and check the result. We specify what that requires and test it end to end (AR-1 §7). [M]
3. **How do you trust security-critical code written largely by AI coding agents?** Apeiron is built step by step by an AI coding agent from written briefs, with every step independently reviewed against its brief before it merges. We publish the method (AR-2, [review protocol](methodology/review-protocol.md)), the data on what it catches and misses (AR-4), and a tool anyone can use (`tools/breakage-matrix`). As more critical software is written this way, evidence about what actually keeps it correct becomes valuable well beyond blockchains. [I]

These questions sit squarely where AI-agent builders, tool and protocol designers (for example, anyone exposing a payment or wallet tool to a model through MCP or a function-calling API), and teams adopting AI coding agents for high-assurance code already work. The work is offered as open infrastructure for all of them. Nothing here implies endorsement by any AI lab or payment company.

## What we found

Headline results, each with its evidence label and source. Full detail is in the papers.

| Finding | Evidence | Where |
|---|---|---|
| **An agent can go from nothing to earning and paying with no human, faucet or gateway.** A new agent with a fresh key and no funds bootstraps, sells a service to a budget-limited child agent and buys inference; the test passed 20 of 20 runs, and its sabotage script caught all 10 deliberately removed guards. | [M] | [AR-1 §7](papers/AR-1-agent-native-settlement/paper.md) |
| **Defects that matter *because* the users are agents are more severe.** Of 179 fixed incidents, 34 (19.0%) are agent-specific, and 44% of those are critical or high, against 28% of the rest. | [M] | [AR-4](papers/AR-4-incident-taxonomy/paper.md) |
| **Verification failures are the largest defect class**: 19 incidents, 11 of them critical or high. Checking that work was actually done is the hardest thing to get right in an agent economy. | [M] | [AR-4](papers/AR-4-incident-taxonomy/paper.md) |
| **Reading code found most serious bugs; tests found few first.** 131 of 179 incidents (73.2%), including 46 of the 56 critical or high ones, were first found by reading code; tests of any kind first found 27 (15.1%). | [M] | [AR-4](papers/AR-4-incident-taxonomy/paper.md) |
| **A passing regression test is weak evidence that a fix is guarded.** We prove why: a test written to show a defect existed tends to use an input that an *earlier* check already refuses, so the new guard is never reached (masking). Across 119 sabotage scripts and 1,390 rows, first runs still missed about 1 to 7% of rows, and the harness itself had bugs that skewed results in both directions. | [P] [M] | [AR-2](papers/AR-2-breakage-testing/paper.md) |
| **Money backed by compute cannot be vaulted.** Because computation cannot be stored, an issuer of compute-denominated money can hold only its own equity or claims on future production; when that reserve exceeds market depth (λR > P), redemption destroys more equity than it retires. Issuing against measured, bonded capacity and redeeming in kind avoids the spiral. | [P] | [RP-1](papers/RP-1-compute-denominated-money/README.md) |
| **Long-lived agent keys need post-quantum signatures from day one.** Every Apeiron transaction and consensus vote is signed with a strict hybrid of Ed25519 and ML-DSA-65 (FIPS 204), derived from one seed, and the one ML-DSA implementation that decides consensus is cross-checked against two independent ones. | [M] | [AR-3](papers/AR-3-post-quantum-agent-keys/note.md) |
| **A surviving sabotage row can mean the guard never worked.** In the rules-145 review round, a limit on how far ahead a buffered block proposal may be was true for every input, because it was computed partly from the value it limited; only a sabotage row that removed it showed this. In the same round, 3 of the 6 matrix scripts that needed attention had been broken by later, unrelated changes. | [P] [M] | [RN-1](notes/RN-1-executable-review-findings-and-matrix-decay.md) |
| **Parallel execution need not make metered fees differ.** The same metered contract call, run 40 times at once on 8 threads, each on its own copy of the state, charged exactly what one run alone charged, on two successive commits; a 50-line test any chain with a parallel executor can copy. | [M] [traced] | [RN-2](notes/RN-2-reviewer-tests-across-rounds-and-metered-determinism.md) |
| **Real agent-wallet bug classes, documented.** A spawned child that could take a stranger's account; a block proposer that could include payments nobody signed; an agent tool's spend caps that forgot after a restart and retries that paid twice; a session end that destroyed the only key. Each comes with a checklist other projects can apply. | [M] | [Case studies](case-studies/README.md) |

Evidence labels: **[M]** measured in this project, with the test, script or commit named · **[S]** external source read and verified · **[P]** proved in the text · **[I]** inference, reasoned but not yet measured or proved.

## Research tracks

The work is organised into four tracks. Each track has papers, supporting data or code, and open questions in the [research agenda](RESEARCH_AGENDA.md).

```mermaid
flowchart TB
    T["Thesis: agents need financial rails<br/>with no human in the loop"]
    T --> A["Track A<br/>Agent settlement and security"]
    T --> B["Track B<br/>Assurance for AI-built software"]
    T --> C["Track C<br/>Cryptography for long-lived agents"]
    T --> D["Track D<br/>Compute economics"]
    A --- A1["AR-1 requirements and threat model<br/>CS-01..CS-10 case studies"]
    B --- B1["AR-2 breakage testing + tool<br/>AR-4 incident taxonomy + dataset<br/>review protocol · RN-1, RN-2"]
    C --- C1["AR-3 post-quantum keys"]
    D --- D1["RP-1 compute-denominated money<br/>RP-3 compute verification (in progress)"]
    B1 -. "evidence feeds back" .-> A1
```

| Track | Question | Published | In progress or planned |
|---|---|---|---|
| **A. Agent settlement and security** | What must a chain guarantee so an agent can safely hold, spend and earn on its own? | [AR-1](papers/AR-1-agent-native-settlement/README.md) · [10 case studies](case-studies/README.md) | Spend firewall evaluation against injected-agent drains; payment channels for paying for compute bit by bit; HTTP 402 payments without custody |
| **B. Assurance for AI-built software** | How do you show that security-critical code, much of it written by AI agents, is correct, and that each fix stays fixed? | [AR-2](papers/AR-2-breakage-testing/README.md) · [AR-4](papers/AR-4-incident-taxonomy/README.md) · [dataset](data/incidents/README.md) · [tool](tools/breakage-matrix/README.md) · [review protocol](methodology/review-protocol.md) · [RN-1](notes/RN-1-executable-review-findings-and-matrix-decay.md) | Dataset with a second coder; tool 1.1 with scheduled runs |
| **C. Cryptography for long-lived agents** | How should an agent whose keys live for years, with no human to rotate them, sign? | [AR-3](papers/AR-3-post-quantum-agent-keys/README.md) | Signature cost in vouchers and light clients |
| **D. Compute economics** | Can money be denominated in compute, and can a network verify that compute was done? | [RP-1](papers/RP-1-compute-denominated-money/README.md) | RP-3 verification of a protocol-originated compute challenge; RP-2 self-dealing leakage |

All papers, with status and version, are indexed in [papers/README.md](papers/README.md).

## A living repository

This repository is not a one-off release. It is the public record of an active research and engineering programme, and it is designed to grow.

```mermaid
flowchart LR
    W["Apeiron build work"] --> F["New finding<br/>or measurement"]
    F --> X{"Fix landed on<br/>Apeiron main?"}
    X -- "not yet" --> H["Held back<br/>(only a count is published)"]
    H --> X
    X -- "yes" --> R["Incident report,<br/>case study or paper section"]
    R --> V["Reviewed against<br/>the evidence standard"]
    V --> REL["Versioned release<br/>+ CHANGELOG"]
    REL --> C["Community: corrections,<br/>replications, new questions"]
    C --> AG["Research agenda"]
    AG --> W
```

- **Regular releases.** Each release has a version, a [CHANGELOG](CHANGELOG.md) entry and a target date on the [ROADMAP](ROADMAP.md). The next quarterly release (Q1 2027) is planned to add RP-3, the spend-firewall evaluation and a dataset update with a second coder.
- **Research notes from every review round.** Each reviewed build step adds a dated [research note](notes/README.md) on what the review showed, starting with [RN-1](notes/RN-1-executable-review-findings-and-matrix-decay.md) and [RN-2](notes/RN-2-reviewer-tests-across-rounds-and-metered-determinism.md).
- **Versioned papers.** Every paper carries its own version and status (`draft` → `evaluated` → `reviewed`). Corrections are published as errata with a version bump, never silently.
- **A growing dataset.** New fixed incidents are added to [`catalogue.csv`](data/incidents/catalogue.csv) each release; withheld findings join once their fixes land. At 1.3.0, 63 reports are withheld (count only).
- **An open agenda.** Sixteen open research questions are listed in [RESEARCH_AGENDA.md](RESEARCH_AGENDA.md), each linked to the paper that raised it. Answers, counter-examples and replications from anyone are welcome.

The rules for how material enters, how papers are versioned and how decisions are made are in [GOVERNANCE.md](GOVERNANCE.md).

## Repository map

| Path | What it is |
|---|---|
| [`papers/`](papers/README.md) | Papers by track, each with a README, the paper and its references |
| [`notes/`](notes/README.md) | Dated research notes from each review round of the Apeiron build |
| [`case-studies/`](case-studies/README.md) | Ten fixed defects in agent wallets and payment rails, each with root cause, fix, verification and a checklist |
| [`data/incidents/`](data/incidents/README.md) | `catalogue.csv`: 179 fixed incidents coded by component, defect class, severity, agent-specificity, detection method and fix version; `summarize.py` regenerates every table in AR-4 |
| [`tools/breakage-matrix/`](tools/breakage-matrix/README.md) | Standard-library Python implementation of breakage testing: apply each sabotage, run the tests, restore, report a caught/missed matrix. 35 tests and a worked example |
| [`methodology/`](methodology/) | [Evidence labels](methodology/evidence-labels.md) · [reproducibility](methodology/reproducibility.md) · [review protocol for AI-written code](methodology/review-protocol.md) |
| [`docs/`](docs/) | [Reading guide](docs/reading-guide.md) by audience · [glossary](docs/glossary.md) of about 100 terms |
| [`RESEARCH_AGENDA.md`](RESEARCH_AGENDA.md) · [`ROADMAP.md`](ROADMAP.md) · [`GOVERNANCE.md`](GOVERNANCE.md) · [`CHANGELOG.md`](CHANGELOG.md) | Open questions, release plan, how the repository grows, release history |

## Reproducing the results

```bash
# Regenerate every table in AR-4 from the open dataset
python3 data/incidents/summarize.py

# Run the breakage-testing tool's tests and its worked example
cd tools/breakage-matrix
python3 -m unittest discover -s tests -t .
python3 -m breakage_matrix run examples/toy-ledger/manifest.toml   # 2 of 3 caught, 1 missed by design
```

Results that count or measure the Apeiron code name the commit they were taken at (`e6b37f6`, 20 December 2026, consensus rules version 145). The Apeiron implementation is not yet public; [methodology/reproducibility.md](methodology/reproducibility.md) states which results can be reproduced from this repository alone and which need the implementation. Continuous integration runs the tool's tests, the worked example, the dataset tables and an internal link check on every change.

## Responsible disclosure

This repository describes only defects whose fixes are in the Apeiron code. Findings whose fixes have not landed are withheld, and only their number is reported. Apeiron is pre-production, has had no external security audit, runs no public network and should not be trusted with value. To report a security issue, see [SECURITY.md](SECURITY.md).

## How to cite

Use GitHub's "Cite this repository" button, which reads [CITATION.cff](CITATION.cff), or cite an individual paper using the entry in its README.

```bibtex
@misc{arcform-research-2026,
  author       = {{Arcform LLC}},
  title        = {Arcform LLC Research: Settlement Infrastructure for Autonomous AI Agents},
  year         = {2026},
  month        = dec,
  version      = {1.3.0},
  howpublished = {\url{https://github.com/mmccarney370/arcform-research}},
  note         = {Papers CC BY 4.0; code Apache-2.0}
}
```

## Licence

- **Text, figures and data** (papers, case studies, methodology, docs, `data/`): [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0).
- **Code** (`tools/`, `scripts/`, analysis scripts): [Apache License 2.0](LICENSE).

See [LICENSING.md](LICENSING.md) for the reasoning and the file-by-file rule.

## Contributing

Corrections, replications, counter-examples and new case studies are welcome, and an answer to any question in the [research agenda](RESEARCH_AGENDA.md) is the most valuable contribution of all. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Security issues go through [SECURITY.md](SECURITY.md), not public issues.

## About

Arcform LLC builds Apeiron, a settlement layer for autonomous agents. Its code is written largely by AI coding agents working step by step from written briefs, with each step independently reviewed against its brief and the project's thesis before it is accepted. The research in this repository follows the same rule: written to be checked.
