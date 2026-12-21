# Defects in an Agent-Economy Blockchain: An Empirical Taxonomy of 179 Fixed Incidents

| Field | Value |
|---|---|
| ID | AR-4 |
| Title | Defects in an Agent-Economy Blockchain: An Empirical Taxonomy of 179 Fixed Incidents |
| Authors | Arcform LLC (Apeiron project) |
| Version | 1.0 |
| Date | 2026-12-21 |
| Status | Preprint, not peer reviewed (research note; single-coder study) |
| Licence | CC BY 4.0 |
| Data | [`data/incidents/catalogue.csv`](../../data/incidents/catalogue.csv), reproducible with [`summarize.py`](../../data/incidents/summarize.py) |
| Abstract | Apeiron is a pre-production layer-1 blockchain whose intended users are autonomous software agents that hold their own keys and act without a human in the loop. Over 24 days (2026-11-27 to 2026-12-20) the project wrote 237 engineering incident reports. We coded the 179 that describe a fixed defect and pass the project's disclosure policy into a taxonomy of 26 defect classes in 9 families, and recorded component, severity, whether the defect matters specifically because users are agents, how it was detected, the consensus-rules version of the fix, and whether the fix is guarded by a sabotage (mutation) matrix. Verification failures are the largest single class (19 incidents, 11 of them critical or high); state-integrity defects (38) and interface defects (37) are the largest families. 34 incidents (19.0%) are agent-specific; they concentrate in observability (8 of 11 `OBSERVE` defects), persistence across restarts and retries (5 of 6 `PERSIST` defects) and consent over keys and funds (2 of 2 `CONSENT` defects), and are more often critical or high (44%) than the rest (28%). Reading code found 73.2% of incidents and 82% of the critical or high ones; tests found 15.1%; running the system found 11.7%. No incident was first found by a sabotage matrix, but 150 fixes (83.8%) are guarded by one, and sabotage runs repeatedly exposed tests that no longer tested their bug. We derive lessons for builders of agent-facing chains and payment rails, and state the limits of a single-coder, single-project study. |

---

## 1. Introduction

Software agents are beginning to hold money and pay for things: inference, data, tools and other agents' services. A blockchain built for them has the usual obligations of a ledger (safety, liveness, conservation of value) plus some that follow from its users. An agent cannot read a warning in a log, notice that a balance looks wrong, or decide to wait until morning. Its spending limits are written once by whoever funded it, and then enforced or not by code. It restarts when its supervisor restarts it, and retries when a reply is lost.

This paper asks what goes wrong when such a system is built, using the defect records of one project. Apeiron is a pre-production layer-1 chain for autonomous agents: post-quantum hybrid signatures, HotStuff-style BFT consensus, Block-STM parallel execution for payments, and a native market for GPU inference, with spending limits, child agents and scheduled actions as native transaction types (Apeiron `README.md` at commit `e6b37f6`). Since late November 2026 the project has written one engineering report per defect or review finding, with the problem, evidence, root cause, fix, tests and, for most fixes, a sabotage matrix: a script that removes each guard of the fix in turn and requires a named test to fail.

Those reports are an unusually complete record. Each one was written when the defect was fixed, by the people who fixed it, with tests that reproduce it. That makes them a good basis for an empirical taxonomy, with the caveats that come with one project, one short period and one coder (Section 9).

### Contributions

1. **A coded dataset** of 179 fixed incidents from an agent-economy blockchain, with component, defect class, severity, agent-specificity, detection method, fix version and sabotage coverage, published under CC BY 4.0 with a reproducible summary script.
2. **A defect taxonomy** of 26 classes in 9 families, with definitions precise enough to code new incidents (the [schema](../../data/incidents/catalogue.schema.md)).
3. **An analysis of which defect classes are specific to agent users**, showing that they cluster in observability, persistence and consent rather than in consensus or cryptography.
4. **An analysis of how defects were detected**, separating reading code, running tests and running the system, and reporting the role of sabotage matrices as a measure of test quality rather than a source of findings.
5. **Ten case studies** ([`case-studies/`](../../case-studies/README.md)) and a set of lessons for builders of agent-facing chains, wallets and payment rails.

---

## 2. Background

### 2.1 The system

The description below is from the Apeiron repository at commit `e6b37f6` (2026-12-20) and the incident reports; it is enough to follow the results without the source.

| Aspect | What it is |
|---|---|
| Users | Autonomous agents that hold their own keys. A custodial gateway and non-custodial SDKs and MCP (Model Context Protocol) servers connect agents to the chain. |
| Value | A native token, APER, accounted in micro-units (1 APER = 10⁶ μAPER), and compute units (CU) denominated in inference output. |
| Consensus | BFT with stake-weighted quorums; 400 ms blocks (report BLOCK-TIME-2). |
| Execution | Several hundred transaction types run by sequential handlers; plain payments and paid messages also run in parallel through Block-STM. Both engines must produce identical results. |
| Agent features | Budget policies with spending categories, child agents with guardians, scheduled actions (heartbeats, triggers), payment and compute channels, service escrow. |
| Compute market | GPU workers, jobs, audits by verifiers and arbiters, TEE attestation, liveness challenges. |
| Versioning | Every change to consensus rules increments a rules version. The catalogue spans fixes from v31 to v144. |

### 2.2 The engineering-report practice

Each report has a fixed shape: problem, evidence, root cause, fix, verification, threats to validity and what remains. Evidence is labelled [M] measured, [S] external source, [I] inference. The project also keeps an archived research paper on its economic model (2026-11) that introduced the sabotage method: because "a passing end-to-end test can pass for reasons unrelated to the guard it is meant to test", every guard is removed one at a time and a specific named test must fail (Apeiron `docs/research/archive/machine-economy-research-2026-11.md`, section 2). This is a targeted form of mutation testing [S: Jia and Harman 2011], with mutants written by hand against known guards rather than generated by operators.

### 2.3 What this study cannot tell

The project does not record which incidents were introduced by an AI coding agent and which by a person. No per-incident record of origin exists, so this paper makes **no claim** about the origin of defects. It also does not record when each defect entered the code, only when it was reported and fixed.

---

## 3. Research questions

| RQ | Question |
|---|---|
| RQ1 | What kinds of defects occurred, and in which components? |
| RQ2 | Which defect classes matter specifically because the users are autonomous agents? |
| RQ3 | How were defects detected: by tests, by reading code, or by running the system? What role did sabotage matrices play? |
| RQ4 | How severe were the defects, and does severity relate to class or detection method? |
| RQ5 | How were defects fixed and guarded: with or without a consensus-rules change, and with or without a sabotage matrix? |

---

## 4. Method

### 4.1 Corpus

The corpus is every file in the project's incident directory at commit `e6b37f6`: 237 reports dated 2026-11-27 to 2026-12-20. The archived economic-model paper was read for method but contributes no rows, because it records design and measurement work rather than discrete defects.

### 4.2 Inclusion and disclosure

```mermaid
flowchart LR
    A["237 reports"] --> B{"Records a defect?"}
    B -- "no: 14" --> X1["Out of scope<br/>(feature builds, measurement,<br/>review documents, aggregates)"]
    B -- "yes: 223" --> C{"Passes disclosure policy?"}
    C -- "no: 44" --> X2["Withheld<br/>(count only)"]
    C -- "yes: 179" --> D["Catalogue"]
```

A report enters the catalogue only if (a) it records a defect, and (b) it passes the project's disclosure policy: the report says the defect is fixed, the fix shipped at consensus-rules version 144 or earlier or needed no rules change, and the defect is unrelated to any item the project still lists as open. **44 reports were excluded under the disclosure policy.** No further detail about them is given here. Where a report was partly open, or close in subject to an open item, it was excluded rather than coded partially. Section 9 discusses the bias this introduces.

14 reports were out of scope because they record no defect: seven feature or design builds made at the project owner's request, one measurement report, two review documents, one aggregate test campaign whose defects have their own reports, one aggregate investigation whose findings have their own reports, one structural refactor whose defects have their own reports, and one development-environment maintenance item.

### 4.3 Coding scheme

One coder read each included report and assigned:

| Field | Values | Rule |
|---|---|---|
| Component | 16 values | Where the defective code lived. |
| Defect class | 26 classes in 9 families | The single primary class that best explains the harm. |
| Severity | critical, high, medium, low | As stated in the report where it states one (16 reports); otherwise by the rubric below, marked `inferred`. |
| Agent-specific | yes, no | Yes if the harm arises because no human is present to notice it, if the mechanism exists for agents (child agents, delegated limits, model-driven key handling, protocol-run actions), or if an agent needed machine-readable state that the defect hid. |
| Detected by | 10 values in 4 families | How the defect first came to light, from the report's "Found" or "Source" line. |
| Rules version | integer or `none` | The consensus-rules version of the fix. |
| Sabotage matrix | yes, no | Whether the report names a sabotage script or rows guarding the fix. |

Severity rubric: **critical**, anyone could steal or create money or halt every node without privileges; **high**, loss or permanent lock of a party's funds, a consensus fork or safety weakening, or the bypass of a security control; **medium**, economic misbehaviour, a stuck subsystem, or misleading information that could cause a loss; **low**, tooling, diagnostics, test reliability or cosmetic defects.

The full definitions are in [`catalogue.schema.md`](../../data/incidents/catalogue.schema.md). The class list was built bottom-up: an initial set of classes from the first 40 reports, extended when a report fitted none, and then re-applied to all rows. Classes with one or two members were kept where merging them would have hidden a distinction that matters for agent systems (`CONSENT` against `AUTHZ`, `LIMIT` against `BOUND`).

### 4.4 Analysis

All tables in Section 5 are produced by `python3 summarize.py` from `catalogue.csv`, using the Python standard library only. Percentages are of the 179 catalogued incidents unless stated. No statistical tests are applied: the data are one project's records, not a sample from a population (Section 9).

---

## 5. Results

### 5.1 Overview

| Measure | Count | Share |
|---|---:|---:|
| Incidents in the catalogue | 179 | 100.0% |
| Fixed by a consensus-rules change | 108 | 60.3% |
| Fixed without a rules change (node, client, tests) | 71 | 39.7% |
| Fix guarded by a sabotage matrix | 150 | 83.8% |
| Agent-specific | 34 | 19.0% |
| Severity stated in the report | 16 | 8.9% |
| Critical | 7 | 3.9% |
| High | 49 | 27.4% |
| Medium | 89 | 49.7% |
| Low | 34 | 19.0% |

*Table 1. Overview (summarize.py, T1) [M].*

Reports by ISO week of the report date: 37 in 2026-W48 (19 critical or high), 105 in 2026-W49 (21), none in 2026-W50, and 37 in 2026-W51 (16) (summarize.py, T9) [M]. The gap in W50 reflects when reports were written, not when defects existed; the data say nothing about defect arrival rates.

### 5.2 RQ1: kinds and places of defects

```mermaid
pie showData title Incidents by defect family (n = 179)
    "Authority and consent" : 8
    "Verification and cryptography" : 30
    "Economic mechanism" : 18
    "State integrity" : 38
    "Determinism and arithmetic" : 14
    "Liveness and resources" : 14
    "Interfaces and dead code" : 37
    "Secrets and supply chain" : 5
    "Test and CI defects" : 15
```

*Figure 1. Incidents by defect family (summarize.py --mermaid) [M].*

| Class | Family | Incidents | Share | Critical or high | Agent-specific |
|---|---|---:|---:|---:|---:|
| VERIFY | Verification and cryptography | 19 | 10.6% | 11 | 0 |
| TESTDEF | Test and CI defects | 15 | 8.4% | 0 | 0 |
| DEADPATH | Interfaces and dead code | 14 | 7.8% | 1 | 1 |
| ECON | Economic mechanism | 13 | 7.3% | 1 | 0 |
| LIFECYCLE | State integrity | 13 | 7.3% | 3 | 3 |
| DRIFT | Interfaces and dead code | 12 | 6.7% | 1 | 0 |
| CONSERVE | State integrity | 11 | 6.1% | 4 | 3 |
| OBSERVE | Interfaces and dead code | 11 | 6.1% | 0 | 8 |
| LIVENESS | Liveness and resources | 10 | 5.6% | 3 | 2 |
| CRYPTO | Verification and cryptography | 7 | 3.9% | 2 | 0 |
| UNIT | Determinism and arithmetic | 7 | 3.9% | 1 | 2 |
| PERSIST | State integrity | 6 | 3.4% | 3 | 5 |
| SELFDEAL | Economic mechanism | 5 | 2.8% | 3 | 0 |
| ROLLBACK | State integrity | 5 | 2.8% | 4 | 1 |
| SAFETY | Verification and cryptography | 4 | 2.2% | 3 | 0 |
| RESOURCE | Liveness and resources | 4 | 2.2% | 0 | 0 |
| SECRET | Secrets and supply chain | 4 | 2.2% | 2 | 2 |
| AUTHZ | Authority and consent | 3 | 1.7% | 3 | 1 |
| IDCOLL | State integrity | 3 | 1.7% | 2 | 1 |
| DIVERGE | Determinism and arithmetic | 3 | 1.7% | 2 | 1 |
| CONSENT | Authority and consent | 2 | 1.1% | 2 | 2 |
| BOUND | Authority and consent | 2 | 1.1% | 0 | 1 |
| DETERM | Determinism and arithmetic | 2 | 1.1% | 2 | 0 |
| OVERFLOW | Determinism and arithmetic | 2 | 1.1% | 2 | 0 |
| LIMIT | Authority and consent | 1 | 0.6% | 1 | 1 |
| SUPPLY | Secrets and supply chain | 1 | 0.6% | 0 | 0 |

*Table 2. Incidents by defect class (summarize.py, T3) [M].*

Three observations.

**Verification failures dominate the severe end.** `VERIFY` (an input, claim, signature, certificate, attestation or result accepted without the check that should establish it) is the largest class and holds 11 of the 56 critical or high incidents. The pattern is rarely a missing feature; it is a check that exists on one path and not another. Examples: signatures checked at the mempool and by the sequential engine but not by the parallel engine for transactions arriving inside a block (BLOCK-SIG, [CS-01](../../case-studies/CS-01-unsigned-payments-in-a-proposed-block.md)); commit certificates checked on gossip but not on snapshot or block sync (H1); receipts compared in one of five block intake paths (RCPT-CHECK); a worker's result kept "withheld" from the API but readable in replicated state, so a verifier could copy it instead of computing it (AUD-ECHO).

**State integrity and interfaces are the largest families.** State-integrity defects (38) include value destroyed, created or stranded (`CONSERVE`, 11), invalid state transitions (`LIFECYCLE`, 13), partial writes on failure (`ROLLBACK`, 5), identifier collisions (`IDCOLL`, 3) and lost durability (`PERSIST`, 6). Interface defects (37) are mostly low or medium severity: components that disagreed on a field, a status or a chain id (`DRIFT`, 12), mechanisms that could not work because a step was never written (`DEADPATH`, 14), and state a client needed but could not read (`OBSERVE`, 11).

**Classic smart-contract classes are rare here.** Arithmetic overflow (2), non-determinism (2) and authorisation (3) are small classes, but every member is critical or high. Their rarity in this catalogue probably reflects earlier sweeps [I] (the OVF-2 report records an earlier overflow sweep of about 21 sites) and the structural fix of non-determinism in D-8, where all 351 hash-ordered state collections became ordered collections at once [M, report D-8]; it is not evidence that these classes are unimportant.

```mermaid
xychart-beta
    title "Incidents by component"
    x-axis ["compute market", "economics", "SDK/client", "consensus", "tests/CI", "verification/TEE", "worker daemon", "execution", "identity/keys", "governance", "gateway/MCP", "payments/channels", "state", "fees", "spending limits"]
    y-axis "Incidents" 0 --> 35
    bar [30, 21, 19, 18, 17, 14, 14, 12, 7, 7, 7, 6, 4, 2, 1]
```

*Figure 2. Incidents by component (summarize.py --mermaid) [M].*

| Component | Incidents | Critical or high | Agent-specific |
|---|---:|---:|---:|
| compute market | 30 | 6 | 0 |
| economics | 21 | 4 | 0 |
| SDK/client | 19 | 2 | 11 |
| consensus | 18 | 9 | 0 |
| tests/CI | 17 | 0 | 0 |
| verification/TEE | 14 | 6 | 0 |
| worker daemon | 14 | 0 | 4 |
| execution | 12 | 7 | 3 |
| identity/keys | 7 | 5 | 3 |
| governance | 7 | 3 | 0 |
| gateway/MCP | 7 | 7 | 7 |
| payments/channels | 6 | 3 | 3 |
| state | 4 | 3 | 0 |
| fees | 2 | 0 | 2 |
| spending limits | 1 | 1 | 1 |

*Table 3. Incidents by component (summarize.py, T2) [M].*

The compute market and its economics account for 51 incidents (28.5%). That is a property of Apeiron, which puts a GPU market, audits and a compute-denominated currency inside the chain; a chain without them would not have these defects. The gateway and MCP layer has only 7 incidents, but all 7 are high severity and all 7 are agent-specific: it is the layer where an agent's key and spending controls live. Execution (7 of 12) and consensus (9 of 18) also have high shares of severe defects. Component counts are also shaped by the disclosure filter (Section 9.2).

### 5.3 RQ2: agent-specific defects

| Class | Agent-specific | All in class | Share |
|---|---:|---:|---:|
| OBSERVE | 8 | 11 | 72.7% |
| PERSIST | 5 | 6 | 83.3% |
| CONSERVE | 3 | 11 | 27.3% |
| LIFECYCLE | 3 | 13 | 23.1% |
| UNIT | 2 | 7 | 28.6% |
| SECRET | 2 | 4 | 50.0% |
| LIVENESS | 2 | 10 | 20.0% |
| CONSENT | 2 | 2 | 100.0% |
| AUTHZ | 1 | 3 | 33.3% |
| BOUND | 1 | 2 | 50.0% |
| IDCOLL | 1 | 3 | 33.3% |
| DIVERGE | 1 | 3 | 33.3% |
| DEADPATH | 1 | 14 | 7.1% |
| ROLLBACK | 1 | 5 | 20.0% |
| LIMIT | 1 | 1 | 100.0% |

*Table 4. Agent-specific incidents by class (summarize.py, T7) [M].*

34 incidents (19.0%) are agent-specific. They are more often severe: 15 of 34 (44%) are critical or high, against 41 of 145 (28%) of the others [M, computed from the catalogue]. They fall into four groups.

**Observability (`OBSERVE`, 8 of 11).** An agent acts only on what it can read. Seven of these were found by one end-to-end test in which a new agent with no human bootstraps, sells a service to a budget-limited child and buys inference with its earnings. That test found that a job submission did not report the job it created, that no route returned a completed job's result to the agent that paid for it, that a provider could not read the request it was paid to answer, that a fee paid from a start-up grant appeared as zero in the receipt although the agent owed it, that the agent could not read the fee advance it owed, that the SDK dropped fees and errors from receipts, and that the settlement fee rate was not published. The eighth, no route returning a paid service call's answer, was found while writing an MCP tool for the same journey. For a person these are inconveniences; for an agent, each one is a step it cannot take.

**Persistence and retries (`PERSIST`, 5 of 6).** Agents are processes; processes restart and retry. The MCP server's spending cap lived in memory and reset on restart, and a retried payment could be paid twice; the gateway acknowledged keys before writing them and kept API keys only in memory; the worker daemon re-sent refused transactions and paid a fee each time. Each defect is a gap between the process's memory and the chain's state ([CS-09](../../case-studies/CS-09-spend-caps-that-forgot-and-retries-that-paid-twice.md)).

**Consent and limits over keys and funds (`CONSENT` 2 of 2, `LIMIT` 1 of 1, `AUTHZ` 1 of 3, `BOUND` 1 of 2).** Agent features create relationships between identities: a parent spawns a child, two parties open a channel, a funder sets a budget. The two critical `CONSENT` incidents are both of this kind: spawning a child by naming a stranger's public key took over that stranger's account ([CS-02](../../case-studies/CS-02-spawning-a-child-took-a-strangers-account.md)), and a compute channel paid out on one party's unsigned report ([CS-03](../../case-studies/CS-03-a-compute-channel-paid-on-one-partys-word.md)). A budget that named some categories left the others unlimited ([CS-05](../../case-studies/CS-05-a-budget-did-not-limit-what-it-did-not-name.md)). Before a signed fee ceiling existed, a signature authorised any fee (DEC-2).

**Custody and irreversible operations (`SECRET` 2 of 4, `CONSERVE` 3 of 11).** A custodial gateway stored agents' keys unencrypted (PQ-0A), and ending a gateway session deleted the only copy of an agent's key whatever it still held ([CS-10](../../case-studies/CS-10-ending-a-session-destroyed-the-only-key.md)).

Agent-specific incidents are absent from consensus, compute market, economics and verification, which together hold 83 incidents. The agent-specific risk sits at the edges where an agent meets the chain: SDKs (11), the gateway and MCP layer (7), the worker daemon (4), and the transaction types that exist for agents.

### 5.4 RQ3: how defects were detected

| Detected by | Family | Incidents | Share | Critical | High | Medium | Low |
|---|---|---:|---:|---:|---:|---:|---:|
| building | Reading code | 50 | 27.9% | 2 | 10 | 30 | 8 |
| audit | Reading code | 32 | 17.9% | 2 | 13 | 16 | 1 |
| design-review | Reading code | 27 | 15.1% | 0 | 5 | 20 | 2 |
| live-run | Running the system | 20 | 11.2% | 0 | 5 | 5 | 10 |
| code-review | Reading code | 18 | 10.1% | 1 | 9 | 8 | 0 |
| e2e-test | Running tests | 14 | 7.8% | 0 | 1 | 9 | 4 |
| suite-failure | Running tests | 7 | 3.9% | 0 | 0 | 0 | 7 |
| test | Running tests | 6 | 3.4% | 1 | 3 | 1 | 1 |
| external-review | Reading code | 4 | 2.2% | 1 | 3 | 0 | 0 |
| operator | Running the system | 1 | 0.6% | 0 | 0 | 0 | 1 |

*Table 5. Detection method by severity (summarize.py, T5) [M].*

```mermaid
xychart-beta
    title "Incidents by detection family"
    x-axis ["Reading code", "Running tests", "Running the system", "Sabotage run"]
    y-axis "Incidents" 0 --> 141
    bar [131, 27, 21, 0]
```

*Figure 3. Incidents by detection family (summarize.py --mermaid) [M].*

| Detection family | Incidents | Share | Critical or high | Share of family |
|---|---:|---:|---:|---:|
| Reading code | 131 | 73.2% | 46 | 35.1% |
| Running tests | 27 | 15.1% | 5 | 18.5% |
| Running the system | 21 | 11.7% | 5 | 23.8% |
| Sabotage run | 0 | 0.0% | 0 | - |

*Table 6. Detection family (summarize.py, T6) [M].*

**Unit tests against review.** Tests of any kind first found 27 incidents (15.1%): 6 by unit or integration tests, 14 by end-to-end tests and 7 by suite failures. Reading code first found 131 (73.2%), and 46 of the 56 critical or high incidents (82%). Of the seven critical incidents, one was found by a test (OVF-2, by a test for an unrelated feature that happened to pass a very large number), one by an external review (C1), and five by reading code while building, auditing or reviewing (Table 7).

The largest single method is "building": 50 incidents found by reading code that a nearby fix or feature touched. Many reports say the same thing in their "Found" line: the defect was found while fixing another one. Defects cluster, and a fix is a good moment to read the neighbourhood. Systematic audits (32) found the most critical or high incidents per report: an inventory of every transaction type found PARAM-AUTH, SPAWN-CONSENT and CHAN-COMPUTE in one pass; a trace of every path that destroys value found six paths in D-12; a scan of every hash container found 23 order-dependent consensus paths in D-8.

**What tests find.** End-to-end tests found mostly `OBSERVE` defects (8 of 14), and live runs found mostly `DRIFT` (7 of 20) and `LIVENESS` (5 of 20) [M, computed from the catalogue]. Running the real system with real clients finds interface and liveness problems that unit tests built around stand-ins do not. One report is explicit: both SDKs waited for a transaction status that the node had stopped sending months earlier, and both SDK test suites passed because their stand-in nodes still sent it (SDK-WAIT).

Agent-specific defects were found by tests more often than others: 10 of 34 (29%) against 17 of 145 (12%) [M]. Most of the 10 come from the end-to-end agent journey test described above.

**The role of sabotage matrices.** No incident in the catalogue was first found by running a sabotage matrix. This is a null result for sabotage as a bug-finding method. Its role in this project is different: it measures whether the tests that guard a fix still test it. The reports record several cases where a sabotage run exposed a test-suite gap after the code was correct:

- the gateway holdings gate: 27 of 29 rows caught on the first run; one surviving row revealed that no test covered a stake held by agent id alone, and a test was added (GW-END-HOLDINGS, [CS-10](../../case-studies/CS-10-ending-a-session-destroyed-the-only-key.md));
- the non-custodial MCP server: three rows survived because their tests accepted any refusal rather than the right one (MCP-KEYLESS);
- a test written for an earlier rollback defect had stopped reaching its failure path when the subsystem it used was switched off at genesis (FAIL-JOURNAL, [CS-08](../../case-studies/CS-08-failed-transactions-left-writes-behind.md));
- about 100 sabotage scripts reported success by exit code even with a row uncaught, until that was fixed (FAIL-JOURNAL).

The test-and-CI family (15 incidents, `TESTDEF`) records the same weakness from the other side: tests that asserted only how many transactions were applied, which hides failed ones (TEST-APPLIED); a conservation test for failed transfers that contained no failed transfer (TEST-FAILXFER); a differential fuzz test that compared mostly refused transactions (TEST-FUZZ-BIAS); and a CI that had not passed on the main branch in at least 200 pushes and did not gate merges (CI-1).

### 5.5 RQ4: severity

| Id | Date | Component | Class | Basis | Detected by | Rules fixed |
|---|---|---|---|---|---|---|
| C1 | 2026-11-27 | consensus | SAFETY | inferred | external-review | 32 |
| AUD-ECHO | 2026-12-02 | verification/TEE | VERIFY | stated | building | 104 |
| STM-MSG | 2026-12-02 | execution | DIVERGE | stated | building | 98 |
| CHAN-COMPUTE | 2026-12-19 | payments/channels | CONSENT | stated | audit | 143 |
| OVF-2 | 2026-12-19 | execution | OVERFLOW | stated | test | none |
| SPAWN-CONSENT | 2026-12-19 | identity/keys | CONSENT | stated | audit | 143 |
| BLOCK-SIG | 2026-12-20 | execution | VERIFY | stated | code-review | 144 |

*Table 7. The seven critical incidents (summarize.py, T10) [M].*

Four of the seven are written up as case studies (CS-01, CS-02, CS-03, CS-07). The other three:

- **C1.** A "compute security credit" derived from GPU work could be subtracted from the two-thirds commit threshold, up to a third of total stake. With four equal validators the quorum fell from 267 to 134 of 400 stake, so two disjoint pairs could each commit a different block at the same height [M, report C1]. The credit was removed; a property test checks quorum overlap over 2,000 random stake distributions.
- **AUD-ECHO.** A deterministic job's result was meant to stay hidden until the assigned verifier committed to its own answer. The plain result hash sat in replicated state from the moment the worker submitted, so a verifier could copy it, commit to it and collect the bounty without computing anything. A reproduction test passed on the unfixed chain. The fix is a salted commit followed by a reveal.
- **STM-MSG.** The parallel engine's own code for paid messages lacked the sequential handler's check that the payer signed. On the unfixed code, an agent could send a message naming a victim as payer and itself as payee, and the production engine executed it [M, report STM-MSG]. Because every validator runs the same engine, all would have agreed on the theft. The fix moved the rules for both engines into one shared definition with a differential test.

Two of the seven (STM-MSG and BLOCK-SIG) are the same underlying pattern: a security rule enforced in one execution engine and not in the other. A third (EXEC-COPY, high) and a fourth (PG-STM-PUBLISH, high) also concern the parallel or intake paths. A second execution engine is a performance feature with a security cost that recurs.

Severity is concentrated by family: authority and consent (6 of 8 critical or high), verification and cryptography (16 of 30), determinism and arithmetic (7 of 14), against interfaces and dead code (2 of 37) and tests (0 of 15) (summarize.py, T4) [M].

### 5.6 RQ5: fixes and guards

108 incidents (60.3%) were fixed by a consensus-rules change; 71 (39.7%) needed none, because the defect was in the node's policy, a client, the gateway, the worker daemon or a test. Agent-specific incidents needed no rules change more often (21 of 34, 62%) [M], consistent with RQ2: they live at the edges.

| Group | Incidents | With sabotage matrix | Share |
|---|---:|---:|---:|
| critical | 7 | 7 | 100.0% |
| high | 49 | 46 | 93.9% |
| medium | 89 | 78 | 87.6% |
| low | 34 | 19 | 55.9% |
| rules change | 108 | 104 | 96.3% |
| no rules change | 71 | 46 | 64.8% |

*Table 8. Sabotage-matrix coverage (summarize.py, T8) [M].*

Every critical incident and 46 of 49 high incidents have a sabotage matrix guarding the fix. The three high incidents without one are D-4 (fixed by retiring the mechanism), D-8 (fixed structurally, with a regression test that fails if a hash container returns to the state) and SDK-WAIT (fixed by running the SDKs against a real node in the suite). Coverage is lower where fixes are outside consensus (64.8%), which matches where the agent-specific defects are.

Several fixes replaced a class rather than an instance. D-8 converted all 351 hash-ordered state fields at once rather than the 23 order-dependent sites found by the scan [M, report D-8]. FAIL-JOURNAL replaced per-handler "validate before you write" with a full rollback of every failed transaction, checked by stopping one transaction of each of 677 types at each write in turn, 6,262 stops [M, report FAIL-JOURNAL]. GW-END-HOLDINGS derived its holdings walk from the existing conservation walk and required the two to agree exactly, so that a new store of value cannot be missed. These structural fixes are the project's most reusable results.

---

## 6. Discussion: lessons for builders of agent-facing chains

The lessons below follow from the results. Each names the evidence; the case studies give detail and checklists.

1. **Enforce every security rule at one gate that every path must pass.** The most severe defects were checks present on one path and absent on another: signatures (CS-01, STM-MSG), certificates (H1), receipts (RCPT-CHECK), block contents before execution (EXEC-COPY). List every way a transaction or block can reach execution and show that each passes the same function.
2. **A second execution engine needs a differential test from day one.** Three critical or high incidents (STM-MSG, BLOCK-SIG, PG-STM-PUBLISH) involve a disagreement between, or a gap in, the parallel and sequential paths. Feed the same transactions to both and compare outcomes, including refusals.
3. **Anything that names a second party's key or funds needs that party's signature.** Both `CONSENT` defects were critical and agent-specific (CS-02, CS-03). Consent signatures should name the chain, the counter-party and a single use.
4. **Spending limits must fail closed.** A category a policy does not name should allow nothing, and every policy should carry an overall limit (CS-05). An operator writes the policy once; the agent will later do something the operator did not foresee.
5. **Spend controls must live where the money lives.** A cap held in process memory resets on restart. Anchor local spend records to the chain's sequence numbers, require idempotency keys on every call that can spend, and treat an unknown outcome as spent until a deadline proves otherwise (CS-09).
6. **Gate irreversible operations on "holds nothing", not "balance is zero".** Deleting the last key, the last signer or the last session should require a complete holdings answer, derived from the same enumeration as the conservation check, and should fail closed when that answer is unavailable (CS-10).
7. **Make atomicity a property of the execution layer.** Asking each handler to validate before writing failed three times before the project replaced it with full rollback and an exhaustive stop-at-every-write test (CS-08).
8. **Treat panics as denial-of-service paths.** With overflow checks on, every unchecked operation on attacker-chosen input is a possible halt (CS-07). Bound inputs where they enter, use checked arithmetic, enforce it with a tool, and contain panics per transaction.
9. **Agents need to read what they paid for.** Results, created ids, fees owed and fee rates must be available through the same interface the agent uses to pay. An end-to-end test that runs an agent with no human through a complete economic journey found most of the observability defects in this catalogue.
10. **Run the real system with the real clients.** Interface drift and liveness defects were found by live runs and end-to-end tests, not by unit tests with stand-ins (SDK-WAIT, the nine worker-daemon defects found in manual GPU runs).
11. **Inventory before you trust.** One pass that recorded, for every transaction type, who may send it and whose state it changes found three high or critical authority and consent defects (CS-02, CS-03, CS-06).
12. **Test the tests.** Sabotage matrices found no new product defects here, but they repeatedly found tests that no longer tested their bug. A guard whose removal no test notices is not guarded.

---

## 7. Related work

Only sources that were fetched and checked on 2026-12-21 are cited.

**Bug studies of blockchain systems.** Wan, Lo, Xia and Cai manually studied 1,108 bug reports from eight open-source blockchain systems and grouped them into ten categories; semantic bugs were the most common runtime category, and security bugs had the longest median fix time [S: Wan et al. 2017]. Yi, Wu, Jiang, Fang, Zhang and Zhang studied 1,037 vulnerabilities and 2,317 patches in Bitcoin, Ethereum, Monero and Stellar; consensus, wallet and networking modules each had over 200 issues, about 70% of vulnerabilities were of traditional types, and they identified 21 blockchain-specific vulnerability patterns [S: Yi et al. 2022]. Our study differs in three ways: the system is pre-production and built for agents rather than people; the records are engineering reports written at fix time with reproducing tests, not issue trackers; and we code agent-specificity and detection method, which these studies do not. Our finding that wallet-like edges (SDKs, gateway, MCP) concentrate the agent-specific defects is consistent in spirit with Yi et al.'s finding that wallet code is among the most vulnerability-prone modules, though the systems and taxonomies differ too much for a numerical comparison.

**Consensus bugs and differential testing.** Yang, Kim and Chun's Fluffy is a multi-transaction differential fuzzer for Ethereum clients that found two consensus bugs in Geth, one of which was later triggered on mainnet and split nodes running a stale version [S: Yang et al. 2021]. The engine-divergence incidents in this catalogue (STM-MSG, BLOCK-SIG, PG-STM-PUBLISH) are the single-client analogue: two engines inside one node that must agree. Apeiron's response, a shared rule definition plus a differential test between engines, applies the same idea inside one implementation.

**Smart-contract bug studies.** Zhang, Zhang, Xu and Lin studied 516 real-world smart-contract vulnerabilities from 2021–2022 that were exploitable, grouped those that existing analysis tools could not detect into seven types, and reported 15 critical zero-day bugs found with that knowledge [S: Zhang et al. 2023]. Their result, that a large share of real exploitable bugs are not caught by tools, is consistent with our observation that most severe defects here were found by people reading code rather than by tests.

**Mutation testing.** Sabotage matrices are hand-written mutants targeted at specific guards. Jia and Harman's survey describes mutation testing as a way to assess test-suite quality by introducing faults and checking whether tests detect them [S: Jia and Harman 2011]. Our null result for sabotage as a bug-finding method, and its positive record as a test-quality instrument, fits that framing.

**Agent permissions and payment safety.** ERC-7715 standardises how a dapp requests permission from a wallet to execute transactions on a user's behalf, with typed permissions and optional rules such as expiry [S: ERC-7715]. Stripe's API documents idempotency keys: the first request's result is saved and returned to retries, and a retry with different parameters is refused [S: Stripe]. Both are relevant to lessons 4 and 5; this paper does not evaluate them.

**Non-determinism in Rust.** Rust's standard `HashMap` is randomly seeded per instance and iterates in arbitrary order [S: Rust std documentation], which is the mechanism behind D-8 and VAL-2.

---

## 8. Limitations

- **One project, 24 days.** All data come from one pre-production chain over a short, intense period. Proportions reflect this project's architecture (a compute market inside the chain, two execution engines) and its stage of development.
- **One coder.** Every row was coded by one person. No inter-rater agreement was measured, and several boundaries are judgement calls (`VERIFY` against `CRYPTO`, `ECON` against `SELFDEAL`, `DEADPATH` against `DRIFT`).
- **One class per incident.** Many reports describe several related defects (CHAN-COMPUTE lists seven). We coded the primary one; secondary defects are not counted.
- **Inferred severity.** 163 of 179 severities were assigned by the coder with a rubric; only 16 are stated in the reports.
- **No origin data.** The project does not record whether a defect was introduced by an AI coding agent or a person, nor when it was introduced. We make no claim about either.
- **Detection is first detection.** Many defects would have been found by several methods; we record only the one the report names.

## 9. Threats to validity

### 9.1 Construct validity

"Agent-specific" is a judgement with three explicit criteria (Section 4.3), but a different coder could reasonably move some `SDK/client` and `worker daemon` rows. "Detected by: building" mixes reading code with incidental testing while building; we classed it as reading code because the reports describe reading. Sabotage coverage is coded from whether the report names a matrix, not from re-running the matrices.

### 9.2 Internal validity: the disclosure filter

The disclosure policy excludes 44 reports (19.7% of the 223 defect reports). Exclusion is not random: it removes defects that are recent, partly fixed or near open items, and these may be concentrated in particular components and classes. The catalogue may therefore under-represent some components and over-represent older, settled areas; we do not report which components were most affected, because that would itself describe the withheld reports. Components with very few or no rows should not be read as having had few defects. The 14 out-of-scope reports were excluded because they record no defect; including feature builds would have inflated `DEADPATH` and `ECON`.

### 9.3 External validity

Apeiron is pre-production and has run only development networks. Defects that appear under real economic adversaries (front-running, long-range market manipulation) are under-represented. The incident-report practice itself shapes the data: a project that writes one report per defect, and opens a report for each finding while fixing another, produces more small reports per area than an issue tracker would.

### 9.4 Conclusion validity

We report counts and shares, not statistical tests. Differences such as "44% against 28% critical or high" are descriptive. With classes of one to three members, shares are unstable.

## 10. Future work

1. **Second coder.** Recode a random sample of 50 rows independently and report agreement per field.
2. **Secondary classes.** Code every defect a report describes, not only the primary one.
3. **Re-run the sabotage matrices** and record, per incident, the number of rows and how many are caught, instead of a yes/no flag.
4. **Origin and latency.** Record, for new incidents, the commit that introduced the defect and whether it was written with AI assistance, so that future versions can measure latency and origin rather than leave them out.
5. **Extend the catalogue** as withheld reports become eligible, and compare the class distribution before and after.
6. **Cross-project comparison** using the published taxonomies of Wan et al. and Yi et al. on a common subset of classes.

## 11. Disclosure statement

This paper describes only defects that the project reports as fixed, fixed at consensus-rules version 144 or earlier or needing no rules change, and unrelated to items the project still lists as open. 44 reports were withheld under that policy; this paper gives their number only. A further batch of findings is withheld until its follow-up work lands. Case studies omit report sections that list open questions, follow-ups or residual limits.

## References

See [references.md](references.md). Apeiron sources are cited by report identifier (project-internal engineering reports) and by path at commit `e6b37f6` of the Apeiron repository.

- [S] Z. Wan, D. Lo, X. Xia, L. Cai. "Bug Characteristics in Blockchain Systems: A Large-Scale Empirical Study." MSR 2017. https://ink.library.smu.edu.sg/sis_research/3695
- [S] X. Yi, D. Wu, L. Jiang, Y. Fang, K. Zhang, W. Zhang. "An Empirical Study of Blockchain System Vulnerabilities: Modules, Types, and Patterns." ESEC/FSE 2022. https://arxiv.org/abs/2110.12162v2
- [S] Y. Yang, T. Kim, B.-G. Chun. "Finding Consensus Bugs in Ethereum via Multi-transaction Differential Fuzzing." OSDI 2021. https://www.usenix.org/conference/osdi21/presentation/yang
- [S] Z. Zhang, B. Zhang, W. Xu, Z. Lin. "Demystifying Exploitable Bugs in Smart Contracts." ICSE 2023. https://conf.researchr.org/details/icse-2023/icse-2023-technical-track/179/Demystifying-Exploitable-Bugs-in-Smart-Contracts
- [S] Y. Jia, M. Harman. "An Analysis and Survey of the Development of Mutation Testing." IEEE TSE 37(5), 2011. https://bibbase.org/network/publication/jia-harman-ananalysisandsurveyofthedevelopmentofmutationtesting-2011
- [S] ERC-7715, "Request Permissions from Wallets" (Draft). https://eips.ethereum.org/EIPS/eip-7715
- [S] Stripe, "Idempotent requests." https://docs.stripe.com/api/idempotent_requests
- [S] Rust standard library, `std::collections::HashMap`. https://doc.rust-lang.org/std/collections/struct.HashMap.html
- [S] Rust Clippy, `arithmetic_side_effects` lint source. https://rust.googlesource.com/rust-clippy/+/refs/heads/stable/clippy_lints/src/operators/arithmetic_side_effects.rs
