# Settlement for Autonomous Agents: Design Requirements and an Agent-Specific Threat Model for a Layer-1 Blockchain

| Field | Value |
|---|---|
| ID | AR-1 |
| Title | Settlement for Autonomous Agents: Design Requirements and an Agent-Specific Threat Model for a Layer-1 Blockchain |
| Version | 1.0 |
| Date | 2026-12-21 |
| Status | Preprint for comment, not peer reviewed. Describes the Apeiron design and the implementation at commit `e6b37f6` (consensus rules version 145). Not peer reviewed. |
| Authors | Arcform LLC (Apeiron project) |
| Licence | CC BY 4.0 |
| Abstract | Software agents are starting to buy compute, data and services without a person approving each payment. Payment rails built for people assume a custodian, an identity check, a confirmation prompt and a fee that is small next to the purchase. None of these holds for an agent that makes thousands of sub-cent payments a day and has no human to ask. We set out what a settlement layer must guarantee to such an agent. We give an actor model in which no human is required on any path, a threat model built around the observation that the most damaging attacker of an agent is often the agent itself after its inputs are poisoned, and eighteen design requirements that follow from it. We map each requirement to mechanisms of the Apeiron Layer-1, labelling what is implemented at commit `e6b37f6` and what is designed only. We report the project's measurements, including an end-to-end test in which an agent starts with no funds and no operator, signs up, sells a service, buys inference with its earnings and repays its fee advance (20 of 20 runs pass), and a four-validator throughput measurement of 2,269 transactions per second. We close with a research agenda of open problems. |

---

## Contents

1. [Introduction](#1-introduction)
2. [Background and related work](#2-background-and-related-work)
3. [System and actor model](#3-system-and-actor-model)
4. [An agent-specific threat model](#4-an-agent-specific-threat-model)
5. [Design requirements](#5-design-requirements)
6. [Mechanisms](#6-mechanisms)
7. [Evaluation](#7-evaluation)
8. [Discussion and open problems](#8-discussion-and-open-problems)
9. [Conclusion](#9-conclusion)
10. [Limitations and threats to validity](#10-limitations-and-threats-to-validity)
11. [Future work](#11-future-work)
12. [References](#12-references)

### Conventions

- **Evidence labels.** [M] measured in this project; [S] an external source we read and checked (numbered references, Section 12); [P] proved or derived by arithmetic shown in the text; [I] our inference, not yet tested.
- **Implementation labels.** **Implemented** means present and enforced at consensus (or in the shipped SDK) at commit `e6b37f6` of the Apeiron repository, consensus rules version 145. **Designed** means specified by the project and not implemented at that commit. **Research** means an open question with no settled design.
- **Code references** take the form `path/to/file.rs` at commit `e6b37f6`. The paper is meant to be read without access to that repository.
- **Units.** 1 APER = 1,000,000 μAPER. CU is the chain's compute-denominated unit (Section 6.6); μCU is a millionth of it.

---

## 1. Introduction

### 1.1 Thesis

The Apeiron project starts from one thesis: autonomous software agents will become economic actors in their own right, and in number they will outnumber the people who deploy them (`VISION.md` at `e6b37f6`). An agent of this kind rents GPU time, buys inference, pays other agents for data and tools, and runs for weeks with nobody watching. Its payments are many, small and frequent. It has no hands to click "confirm" and, often, no person who could be asked in time [I].

The industry is already building for this case. Google's Agent Payments Protocol (AP2) defines a "human-not-present" mode in which a user signs an Intent Mandate in advance and the agent later produces the purchase on its own [S 8]. Stripe and Tempo published the Machine Payments Protocol in March 2026 [S 18], and Tempo's mainnet launched with sessions that reserve funds up front and batch many small payments into one settlement, with design partners that include Anthropic, OpenAI, Visa and Mastercard [S 19]. Coinbase and Cloudflare formed the x402 Foundation to standardise payment over HTTP 402 [S 15]. Coinbase ships "agentic wallets" with session caps and per-transaction limits [S 6].

Most of these systems keep a human, or a human-run institution, somewhere in the money path: a custodian that holds the key, a card issuer that answers an authorisation webhook, an identity provider that vouches for the principal. This paper asks the opposite question. If no human is required on any path, what must the settlement layer itself guarantee, and against whom?

### 1.2 Why rails built for people fail agents

Each assumption of human-centric rails breaks in a specific way for an agent.

1. **Custody.** A custodial wallet puts a third party between the agent and its money. Coinbase's agentic wallets keep keys in Coinbase enclaves so that the model never sees them [S 6]. That protects the key from the model, which is valuable, but makes the custodian a party to every payment and a point at which service can be withdrawn. An agent that holds its own key avoids the dependency but must then be protected from misuse of that key by its own compromised reasoning (Section 4).
2. **Identity checks.** Card networks require agents to be registered and verified before they pay [S 24], and the KYAPay draft binds an agent token to a verified human or organisational principal [S 25]. Accountability of this kind is legitimate, but making it a precondition of holding money means an agent cannot exist economically until a person has acted.
3. **Confirmation prompts.** Wallets ask a person to approve each signature. The Bybit loss of February 2025 showed that even trained human signers approve what a tampered interface shows them; the NCC Group analysis concludes that signer authority should be reduced and policy checked independently of the signer [S 49]. An agent has no such prompt at all. Whatever limits exist must be enforced somewhere the agent cannot argue with.
4. **Card networks.** Card spend controls are real-time and expressive, with per-authorisation and interval limits and merchant-category filters, but the authorisation decision is made by the issuer's or platform's server within about two seconds, purchases usually settle one to two days later, and disputes run on a timescale of months [S 7]. That is acceptable for a person buying a ticket. It is a poor fit for an agent buying a thousand inference calls a minute [I].
5. **Per-transaction fees.** A scheme that settles one on-chain transaction per request, such as x402's `exact` scheme [S 13], pays a base fee on each payment. At sub-cent prices the fee can exceed the payment [I]. Batching schemes exist for exactly this reason [S 14, S 19].
6. **Latency.** Agents chain calls. A payment that takes seconds to finalise, or days to settle, adds that delay to every step of a pipeline [I].

There is a seventh failure that has no human analogue. An agent's own inputs are an attack surface. In May 2026 a prompt written in Morse code caused two AI agents to move about three billion tokens, worth an estimated US$150,000 to $200,000, out of a verified wallet; the OECD incident monitor records that the exploit relied on how the AI interpreted input, "not on smart contract vulnerabilities" [S 48]. The key was never stolen. The attacker used the agent's own authority. A settlement layer for agents must therefore assume that a correctly signed transaction may still be one its signer would not have wanted.

### 1.3 Contributions

1. **An actor model with no human in the loop** (Section 3). We define the parties to agent settlement (agent, funder or parent, guardian, service provider, worker, validator, read node, relayer) and state "no human required on any path" as a requirement rather than an aspiration. An optional responsible party may stand behind an agent, but never in its signing path.
2. **An agent-specific threat model** (Section 4). Fifteen threats in a STRIDE-style table, with attacker capabilities, assets and trust boundaries, and two diagrams for trust boundaries and money flows. The model gives first rank to authorised-but-unintended spending by an agent whose reasoning has been subverted.
3. **Eighteen design requirements, R1 to R18** (Section 5), each with its rationale, the threats it answers, the design that meets it, and the questions it leaves open.
4. **A mapping from requirements to mechanisms** in the Apeiron Layer-1 (Section 6), each labelled Implemented, Designed or Research at commit `e6b37f6`. The mechanisms cover keys held by the agent, signed spend limits, starting from zero, micropayment channels, HTTP 402, compute-denominated settlement, trust that does not gate money, a compute market, and the chain's machine-readable surface.
5. **An evaluation** (Section 7), with measured results labelled by source: an end-to-end "agent from nothing" test, a multi-host throughput measurement, a census of the code base and its test and sabotage apparatus, and analytical bounds. Negative and null results are reported.
6. **A research agenda** of open problems (Section 8) that we believe any agent settlement layer must solve, not only this one.

### 1.4 Scope and disclosure

This is a design paper. It describes what a settlement layer for agents should guarantee and how Apeiron's design meets each guarantee. It does not report, requirement by requirement, whether the current implementation conforms. The project runs a continuous internal adversarial review; fixed findings are published with evidence in the repository, and **a further batch of findings is withheld until its follow-up work lands**. Where a requirement is not yet met by a shipped mechanism, Section 5 states the requirement and the design, and Section 8 states the open research question, in general terms.

Apeiron is pre-production. It has had no external security audit, runs no public network, and should not be trusted with value (`WHITEPAPER.md` §29 at `e6b37f6`).

---

## 2. Background and related work

### 2.1 Account abstraction

ERC-4337 adds programmable accounts to Ethereum without consensus changes: users submit `UserOperation` objects to a separate mempool, bundlers package them into calls to a singleton `EntryPoint` contract, each account runs its own validation logic, and paymasters may sponsor fees [S 1]. Because validation is arbitrary code, bundlers need rules to stop denial of service; ERC-7562 supplies them, including a stake of about US$1,000 locked for a day for entities that want broader access, reputation that throttles or bans entities whose operations are seen but not included, and a limit of ten pending operations per unstaked paymaster [S 2]. ERC-7579 standardises modular accounts and warns, in its rationale, that a module allowed both to validate and to execute "could allow a validator to execute arbitrary transactions on behalf of the smart account" [S 3].

The lesson we take is architectural. Account abstraction puts policy in the account's contract, and the policy is only as good as that contract and its modules. A Layer-1 designed for agents can instead put the policy in consensus, where one audited implementation serves every account [I].

### 2.2 Session keys, spend permissions and mandates

ERC-7715 standardises how an application asks a wallet for a scoped permission: a type, type-specific data and optional rules such as an `expiry`. Its security considerations say applications "should only request the permissions they need" and should attach a reasonable expiry, and that wallets must enforce and display what was granted [S 4]. Coinbase's spend permissions follow the same shape: account, spender, token, allowance, period, start and end, revocable on chain [S 5]. Card issuing for agents offers per-authorisation and interval limits, merchant-category controls, single-use cards per task and real-time authorisation; interval limits reset at calendar boundaries, at midnight UTC [S 7]. AP2 separates an Intent Mandate (the instruction and its limits, signed in advance) from a Cart Mandate (the exact purchase) [S 8].

On the fee side, Cosmos's `x/feegrant` module gives the closest consensus-level model: a `BasicAllowance` with a spend limit and expiry, a `PeriodicAllowance` with a per-period cap, an `AllowedMsgAllowance` that restricts message types, and an expiry queue that prunes dead grants [S 9]. Sui's sponsored transactions require both user and sponsor to sign the whole transaction including gas data, so neither can alter it after signing [S 10].

### 2.3 Payment channels

Payment channels move many payments off chain and settle the net. Filecoin's channels are unidirectional, funded by the sender, with per-lane vouchers in which a higher nonce supersedes a lower one; the recipient can record a voucher without closing, either party can start a settlement window (twelve hours in the specification), and late vouchers are accepted until the window ends [S 11]. Multi-hop networks add routing and with it griefing: Mizrahi and Zohar show that an attacker holding many unresolved payments can lock most of a simulated Lightning network's capacity for days for under half a bitcoin [S 12]. The x402 `batch-settlement` scheme uses cumulative vouchers signed by the payer, periodic batched claims by the seller, and a payer withdrawal after a configurable delay, with unclaimed value returning to the payer [S 14]. MPP sessions reserve funds up front and batch many small payments into one settlement [S 19].

### 2.4 HTTP 402 and agent payment protocols

The x402 v2 specification defines a `PaymentRequired` object carried in a response header, a signed `PaymentPayload` returned by the client, and a facilitator with a read-only `/verify` and a `/settle` that commits payment; networks are named with CAIP-2 identifiers [S 13]. Cloudflare's proposed deferred scheme separates the signed commitment, made with HTTP Message Signatures, from later batched settlement [S 15]. The IETF draft for a `Payment` HTTP authentication scheme requires servers to bind the challenge identifier to its parameters (it recommends HMAC-SHA256), requires single-use proofs, requires that concurrent requests carrying one credential produce at most one settlement, and defines a `Payment-Receipt` header and a method registry [S 16]. L402 combines a macaroon with a Lightning invoice preimage; its specification notes that the credential is a reusable bearer token that can be replayed if intercepted [S 17].

### 2.5 Agent identity, trust and discovery

ERC-8004 defines an identity registry (an ERC-721 token per agent pointing to a registration file that lists A2A, MCP and other endpoints), a reputation registry for client feedback, and a validation registry; it states that Sybil attacks are possible and leaves filtering to reputation systems [S 20]. An empirical study of 173,473 ERC-8004 registrations across three chains found that only 3 to 15 percent exposed a valid registration file with a live endpoint, that Sybil-flagged records made up 41.4 to 96.3 percent of non-revoked scored feedback, that 98.7 to 100 percent of feedback carried no payment or task evidence, and that one feedback record costing about US$0.003 to $0.055 could move the median agent across a 90-point trust threshold. Its recommendations include requiring feedback to reference a verifiable interaction, making influence cost scale with value, and bounding influence per funding cluster [S 21].

ERC-8183 defines job escrow with client, provider and evaluator roles; its security notes state that the evaluator is trusted, that "a malicious evaluator can complete or reject jobs arbitrarily", and that the protocol has no dispute resolution [S 22]. Visa's Trusted Agent Protocol has agents sign HTTP requests with RFC 9421 message signatures that merchants verify [S 23]. Mastercard requires trusted agents to be registered and verified [S 24]. The KYAPay draft defines a token naming a principal, an agent platform and an agent, with pairwise subject identifiers per target and minimal disclosure [S 25]. W3C published Verifiable Credentials 2.0 and Bitstring Status List as Recommendations on 15 May 2025 [S 26].

For discovery, the A2A protocol publishes an Agent Card at `/.well-known/agent-card.json` and requires encrypted transport in production [S 27]. The MCP Registry holds metadata for public MCP servers, verifies namespaces through DNS, GitHub or HTTP challenges, and relies on manual takedown for spam [S 28]. `llms.txt` proposes a Markdown map of a site for language models [S 29].

On reputation computation, EigenTrust defines global trust as the stationary vector of normalised local trust, anchored by pre-trusted peers, and notes that Sybil attacks "can be avoided by imposing a cost of entry" [S 30]. On adjudication, the P + ε attack shows that a Schelling-point vote can be flipped at zero cost by a credible bribe [S 32].

### 2.6 Light clients and bridges

Bridges are where much value has been lost. Ronin lost about 173,600 ETH and 25.5 million USDC when five of nine validator keys were compromised, and the breach went unnoticed for six days [S 35]. Nomad lost over US$190 million after an upgrade initialised its trusted root to `0x00`, so every message passed, and attackers replayed earlier transactions with their own address as recipient [S 36]. A systematisation of 34 bridge exploits groups them into private-key leaks, authentication bypass, fraudulent proofs, bad business logic, bad access control, malicious events, replay and front-running [S 37]. Chainalysis estimated, at the time of the Nomad hack in 2022, that more than two-thirds of the crypto stolen that year came from bridge hacks, about US$2 billion [S 38].

The trust-minimised alternative is a light client. zkBridge proves header validity in a SNARK so that the relay network is "trusted only for liveness", and reports on-chain verification falling from about 80 million gas to under 230,000 [S 33]. SP1 Helios proves Ethereum's beacon-chain consensus and stores verified execution state roots on the destination chain [S 34]. Chainlink CCIP adds token-bucket rate limits per lane and direction as a second layer, rejects any transfer above bucket capacity, and advises setting inbound limits 5 to 10 percent above outbound [S 39].

### 2.7 Verifiable compute and trusted execution

TrueBit names the verifier's dilemma, that rational verifiers stop checking when checking does not pay, and answers it with forced errors and a jackpot [S 40]. Refereed delegation sends a job to several providers and bisects a disagreement to one step: Verde narrows a training dispute to a single operator and relies on bitwise-reproducible kernels with 30 to 70 percent overhead on large matrix products, under the assumption that at least one provider is honest [S 41]; opML runs a bisection game over a fraud-proof virtual machine made deterministic with fixed-point or software floating point [S 42]. Inference at temperature zero is not reproducible by default because server batch size changes the computation; batch-invariant kernels make it reproducible [S 43]. Trusted execution environments lower the cost of verification but are not a root of trust on their own: TEE.fail extracted attestation keys from DDR5 servers with an interposer costing under US$1,000 and showed that the keys could be used to undermine GPU confidential computing [S 44].

### 2.8 Post-quantum signatures

NIST published FIPS 204 (ML-DSA, lattice-based) and FIPS 205 (SLH-DSA, hash-based, from SPHINCS+) on 13 August 2024 [S 45, S 46]. Ethereum's stated plan is to let an account keep its address, add new signature types and retire the original key, with hash-based schemes as the target [S 47].

### 2.9 Key-management failures

Recovery logic fails at its edges. Argent's wallet required ⌈guardians/2⌉ signatures for recovery, which is zero for a wallet with no guardians, so anyone could take over such a wallet after the waiting period (CVE-2020-15302) [S 50].

### 2.10 Comparison on agent-relevant axes

Table 1 places the Apeiron design beside common alternatives. Cells describe the mechanism named in the cited source; "n/a" means the source does not address the axis. Apeiron cells distinguish what is implemented at `e6b37f6` (Impl.) from what is designed only (Des.).

**Table 1. Settlement options compared on axes that matter to an agent.**

| Axis | Custodial agent wallet [S 6] | Card issuing for agents [S 7, S 24] | Smart account with spend permissions [S 1, S 4, S 5] | Channel or session payments [S 11, S 14, S 19] | Apeiron (this paper) |
|---|---|---|---|---|---|
| Who holds the key | Provider's enclave | Issuer; agent holds a card credential | Account owner; session key for the agent | Payer | Agent (Impl.) |
| Where limits are enforced | Provider service | Issuer authorisation (webhook within about 2 s) | Account contract | Deposit bounds exposure | Consensus, measured from state (Impl.); destination and time scoping (Des.) |
| Can start with no human or funds | n/a | No: registration and verification required [S 24] | Needs a funded account or a paymaster | Needs a funded deposit | Yes: self-signed sign-up with a repayable fee advance (Impl.) |
| Interval semantics | n/a | Calendar intervals from midnight UTC | Period field | Not applicable | Periodic budgets (Impl.); token-bucket refill (Des.) |
| Per-payment on-chain cost | n/a | Card fees | One transaction per payment | Amortised over a batch | Amortised over a claim (Des. channel v2) |
| HTTP 402 support | n/a | Via MPP | Via x402 `exact` [S 13] | x402 `batch-settlement`, MPP | Non-custodial facilitator (Des.) |
| Post-quantum signatures | n/a | n/a | Planned for Ethereum accounts [S 47] | n/a | Ed25519 and ML-DSA-65, both required, from genesis (Impl.) |
| Compute settled with money | No | No | No | No | Native job market and compute-denominated unit (Impl.) |
| Trust-minimised reads for the agent | n/a | n/a | Light clients exist off-protocol | n/a | Proof endpoints served (Impl.); client verification in SDKs (Des.) |

The table is a positioning aid, not a ranking: each alternative makes a coherent trade, and the Apeiron design trades the network effects of an established chain for the ability to put agent-specific policy in consensus [I].

---

## 3. System and actor model

### 3.1 Actors

**Table 2. Actors.**

| Actor | Role | Holds | Trusted for |
|---|---|---|---|
| **Agent (A)** | Autonomous program that signs transactions. Its decisions come from a model whose inputs it does not control. | Its own keys; balances; limits it has accepted | Nothing by the chain. The chain treats every agent signature as valid authority and every agent decision as possibly subverted. |
| **Agent runtime** | The agent's process: model, tool layer, signer, keystore (Figure 1) | Keystore, spend ledger | The signer and tool layer are trusted by the agent's deployer more than the model is [I]. |
| **Funder or parent (P)** | Supplies money: endows an agent, spawns a child, or grants an allowance | Its own funds; a grant or a child's endowment | Nothing. A parent's power over a child is what the child's limits say, enforced by consensus. |
| **Guardian (G)** | Holds the power to loosen an agent's limits. May be another agent, a multisignature account or a cold key. | A guardian role recorded on chain | Only for the powers the role grants, and only on the timescales the chain enforces |
| **Service provider (S)** | Sells a service to agents through escrow, channel or HTTP 402 | A listing; an endpoint | Nothing. Delivery is checked by the buyer, a verifier or arbitration. |
| **Worker (W)** | Sells compute through the job market; bonded | Stake; attested hardware | Nothing beyond its bond and what audits establish |
| **Validator (V)** | Orders and executes transactions; votes in arbitration | Stake; consensus keys | Safety while more than two-thirds of stake is honest (BFT assumption) |
| **Read node (N)** | Serves state and proofs to agents over RPC | A copy of state | Nothing under the design: answers must be checked against quorum-signed headers (R13). |
| **Relayer, prover or facilitator (F)** | Carries proofs, settles HTTP 402 payments, submits channel claims | No custody | Liveness only |
| **Responsible party (H), optional** | A person or organisation that is accountable for an agent off chain | Credentials issued about the agent | Nothing on chain. Never a signer. |

### 3.2 No human in the loop as a requirement

We state the defining requirement first, because every other requirement is shaped by it.

> **A0. No human is required on any path.** Every operation an agent needs (start, earn, spend, recover a key, dispute a delivery, exit a channel, change its limits) must be completable by agents and protocol rules alone. A human may take any role an agent can take, by choice, but no rule may require one.

A0 is not a claim that humans are absent. A person may deploy an agent, fund it, act as its guardian or stand behind it as a responsible party. A0 says only that the protocol never waits for a person. Three consequences follow.

1. **Escalation goes to a guardian, not to a human.** Where a design would escalate an over-limit action, it escalates to the account's guardian, which may itself be an agent or a multisignature account [I].
2. **Accountability is a credential, not a key.** A responsible party is linked to an agent by a credential the agent chooses to present, never by a power to sign, freeze or veto. If an operator wants such a power, the agent must name it as a guardian, which is visible on chain and bound by delays (Section 6.1).
3. **No protocol pause of user funds.** A global pause is a human in the loop by another name. The design instead allows narrowly scoped circuit breakers on optional families, set through governance with a timelock, and leaves a chain halt to validators as a social act [I].

### 3.3 Trust assumptions

- **Consensus.** Byzantine fault-tolerant ordering with finality on a quorum of more than two-thirds of stake (`WHITEPAPER.md` §5). Safety assumes fewer than one-third of stake is Byzantine.
- **Cryptography.** Ed25519 and ML-DSA-65 signatures are both required on every transaction; forging a transaction requires breaking both schemes (`crates/apeiron-crypto/src/hybrid.rs`). SHA3-256 is collision resistant.
- **The model is untrusted.** We assume an adversary can, at some point, control the text the agent's model reads and therefore influence what the agent decides to sign. This is the assumption that distinguishes an agent threat model from a wallet threat model.
- **The signer is less exposed than the model.** We assume the component that holds keys and enforces local policy is separated from the model so that the model cannot read keys or bypass local checks directly [I]. The chain's guarantees do not depend on this; they are the last line if it fails.
- **Read nodes are untrusted** under the design (R13).
- **Counterparties are untrusted**, rational and possibly colluding with each other but not with a supermajority of validator stake.

### 3.4 The agent runtime

Figure 1 decomposes the agent and shows the boundaries the threat model uses.

```mermaid
flowchart LR
  subgraph EXT["Untrusted inputs"]
    W1["Web pages, tool outputs, messages from other agents"]
  end
  subgraph RT["Agent runtime"]
    M["Model: decides what to do"]
    T["Tool layer: local policy, spend ledger, simulation"]
    S["Signer and keystore"]
  end
  subgraph CH["Apeiron chain"]
    MP["Mempool admission: fee ceiling"]
    G["Spend guard and limits"]
    X["Execution and settlement"]
  end
  subgraph CP["Counterparties"]
    SP["Service providers and workers"]
    RN["Read nodes"]
  end
  W1 -->|"B1: prompt and data"| M
  M -->|"B2: tool call"| T
  T -->|"B3: sign request"| S
  S -->|"B4: signed transaction"| MP
  MP --> G --> X
  X -->|"payments"| SP
  RN -->|"B5: state and proofs"| T
  SP -->|"B6: deliveries"| M
```

*Figure 1. Agent runtime and trust boundaries B1 to B6. Text crossing B1 and B6 can steer the model. The tool layer (B2) and the chain (B4) are the two places where limits can be enforced in code rather than in prose. B5 is where a lying read node can deceive the agent.*

---

## 4. An agent-specific threat model

### 4.1 Adversary capabilities

| ID | Capability |
|---|---|
| AC1 | Controls some text the agent's model reads (prompt injection, poisoned memory, a malicious tool or counterparty response). |
| AC2 | Reads or copies data from the agent's runtime, including a keystore at rest or memory, through a software compromise of the host. |
| AC3 | Operates many identities cheaply (Sybil). |
| AC4 | Acts as a counterparty: a service provider, buyer or worker that may cheat on delivery or payment. |
| AC5 | Operates one or more read nodes, relayers or facilitators. |
| AC6 | Controls less than one-third of validator stake, or can bribe some arbitrators. |
| AC7 | Controls or corrupts an external system the chain connects to (another chain, a bridge committee, an attestation vendor key). |
| AC8 | Holds a cryptographically relevant quantum computer at some future date, and records traffic and signatures today. |

### 4.2 Threats

Table 3 lists the threats. STRIDE categories: S spoofing, T tampering, R repudiation, I information disclosure, D denial of service, E elevation of privilege.

**Table 3. Agent-specific threats.**

| ID | Threat | STRIDE | Capability | Asset at risk | Answered by |
|---|---|---|---|---|---|
| T1 | **Key exfiltration from the agent runtime.** The keystore or an in-memory key is copied. | S, E | AC2 | All funds and identity | R1, R2, R4, R6 |
| T2 | **Injection-driven spending.** The model is steered to sign valid transactions that pay the attacker. No key is stolen. | E (confused deputy) | AC1 | Funds within the agent's authority | R5, R6, R16 |
| T3 | **Runaway loops.** A bug or adversarial input makes the agent repeat a paying action, including fee-only failures. | D | AC1 | Balance, fee budget | R5, R6 |
| T4 | **Delegated-key escalation.** A narrowly delegated key (session key, allowance holder) acquires authority beyond its grant, such as changing keys or creating further grants. | E | AC1, AC2 | Account control | R3, R4 |
| T5 | **Sybil sign-ups that drain subsidies.** Many identities each claim a free start. | D, E | AC3 | Subsidy pool | R7 |
| T6 | **Starving free entry.** One party occupies a capped free admission lane so genuine newcomers cannot start. | D | AC3 | Access for new agents | R7 |
| T7 | **Counterparty non-delivery or free-riding.** A provider takes payment and delivers nothing or garbage; or a buyer receives the work and then reclaims payment. | T, R | AC4 | Price of a service | R8, R10 |
| T8 | **Self-dealing and wash activity.** An agent pays itself or its siblings to inflate volume, reputation or rewards. | S, T | AC3, AC4 | Reputation signals; reward pools | R11 |
| T9 | **Lying read node.** A node reports "you were paid" or a false balance. | S, T | AC5 | Agent decisions | R13 |
| T10 | **Bridge compromise.** A committee key, a forged proof, a replayed deposit or a mis-initialised verifier mints or releases value. | T, E | AC7 | Bridged assets; supply | R15 |
| T11 | **Quantum adversary.** Classical signatures are forged once a quantum computer exists; long-lived exposed keys are most at risk. | S | AC8 | Every account | R2 |
| T12 | **Compute fraud.** A worker returns cheap or wrong results; auditors copy instead of computing; hardware is spoofed. | T, R | AC4, AC6 | Payments for compute; compute-backed money | R12 |
| T13 | **Resource exhaustion of the chain.** Work or state that is not priced is used to degrade the chain for everyone. | D | AC3 | Liveness; validator cost | R14 |
| T14 | **Upgrade and governance capture.** Code holding agents' funds is replaced, or a rules change is pushed without notice. | T, E | AC6 | Funds in contracts; rules | R17, R18 |
| T15 | **Metadata exposure.** Who pays whom, and who talks to whom, is published, revealing an agent's strategy or graph. | I | Any observer | Strategy, privacy | R9, R10 (Section 8) |

**Ranking.** We rank T2 first. It is the loss mode seen in practice [S 48], it bypasses every protection that is about keys, and it scales with an agent's authority rather than with an attacker's skill. T1 ranks second because a stolen key, unlike a steered model, acts at machine speed without even the agent's own sanity checks. T4 ranks third because delegation is how agents limit T1 and T2, so a flaw in delegation turns the cure into the disease [I].

### 4.3 Trust boundaries and money flows

Figure 2 shows how value moves between actors under the design, and where each flow is bounded.

```mermaid
flowchart TB
  F["Funder or parent"] -->|"endowment, bounded by child budget"| A["Agent"]
  F -.->|"allowance: money stays with funder until spent"| A
  POOL["Subsidy pool"] -->|"fee advance, repaid from first income"| A
  A -->|"escrowed price"| ESC["Service escrow"]
  ESC -->|"on acceptance or decision"| S["Service provider"]
  A -->|"deposit"| CH["Payment channel"]
  CH -->|"claims of payer-signed vouchers"| S
  CH -->|"remainder on exit"| A
  A -->|"job payment, CU-stated with APER ceiling"| J["Job market"]
  J -->|"on verified delivery"| W["Worker"]
  A -->|"fee within signed ceiling"| FEES["Fee distribution"]
  FEES --> V["Validators and stakers"]
  FEES --> WP["Worker and protocol pools"]
  FEES --> POOL
  GD["Guardian"] -.->|"may loosen limits after delay"| A
```

*Figure 2. Money flows. Solid arrows move value; dashed arrows are authority. Every solid arrow leaving the agent passes through the spend guard (Section 6.2). Channel and escrow flows are bounded by deposits; the fee flow is bounded by the signed fee ceiling.*

### 4.4 Out of scope

- Correctness of the agent's model or of the services it buys, beyond what verification can establish.
- Physical attacks on validator hardware, beyond the note that trusted execution is never the sole basis of a guarantee (R12).
- Off-chain legal and regulatory compliance, except that the design places it at the edges (bridges, hosted gateways), never in the core [I].
- Denial of service against a single agent's network connection.

---

## 5. Design requirements

Each requirement is stated normatively, followed by its rationale, the threats it answers (Table 3), the design that meets it, what exists at commit `e6b37f6` where that is relevant, and the questions it leaves open. Requirement A0 (no human in the loop, Section 3.2) applies to all of them. Section 1.4 explains why we report designs and open questions rather than per-requirement conformance.

**Table 4. Requirements at a glance.**

| ID | Requirement | Threats |
|---|---|---|
| R1 | The agent holds its own keys; no core operation needs a custodian | T1 |
| R2 | Post-quantum authentication from genesis, with a hash-based floor | T11 |
| R3 | Delegated authority is positive, bounded and never authority-changing; every debit is authorised by the debited account | T4, T2 |
| R4 | Key changes are delayed, visible and cancellable by a higher tier | T1, T4 |
| R5 | Spend limits are enforced in consensus and measured from state | T2, T3 |
| R6 | Limits scope destinations and time, not only amounts | T2, T1 |
| R7 | An agent can start from nothing, at bounded and fairly allocated cost | T5, T6 |
| R8 | Micropayments cost near zero per payment and never trap funds | T7, T13 |
| R9 | Web payments (HTTP 402) work without custody | T7, T15 |
| R10 | Service escrow is decided by neither party alone | T7 |
| R11 | Reputation never gates money; feedback is bound to payment | T8 |
| R12 | Paid compute is metered and verifiable, never trusted on hardware claims alone | T12 |
| R13 | Agents can verify what read nodes tell them | T9 |
| R14 | Every resource is priced and execution is deterministic | T13 |
| R15 | Bridges rest on proofs, are rate-limited and conserve supply | T10 |
| R16 | The chain's surface is machine-readable and refusals are machine-legible | T2, T3 |
| R17 | Rules and code change only with notice, at known heights | T14 |
| R18 | No protocol pause of user funds; accountability without signing power | T14, A0 |

### R1. The agent holds its own keys

**Requirement.** Every core operation must be signable by a key that the agent itself holds. No core operation may require a custodian, a hosted signer or a gateway.

**Rationale.** A custodian can refuse service, be compelled, fail or be breached, and it puts a human-run institution into the money path, which A0 forbids. Holding keys moves risk onto the agent's runtime (T1), so R1 is meaningful only together with R3 to R6, which bound what a stolen or misused key can do.

**Threats.** T1.

**Design.** Keys are generated in the agent's process and signed transactions are produced client-side. Keys at rest are sealed with a memory-hard key derivation and authenticated encryption. Local spend records are written before signing so that a crash cannot make the agent forget what it may have paid. Agents that want stronger key isolation can run the signer in a separate process or enclave from the model; the chain does not depend on it.

**At `e6b37f6`.** *Implemented:* client-side signing SDKs in Rust, TypeScript and Python that share one compiled signing core, so TypeScript and Python produce byte-identical signing bytes (`sdks/signer-core`, `WHITEPAPER.md` §27); keystores using Argon2id and AES-256-GCM; a non-custodial MCP server for agent frameworks whose every spending tool takes a maximum spend and an idempotency key, backed by a hash-chained, fsynced ledger that fails closed (`sdks/python/apeiron-mcp/apeiron_mcp/ledger.py`). A custodial HTTP gateway also exists in the repository for convenience; it is not on any core path.

**Open questions.** How should an agent prove to a counterparty that its key is held in a particular kind of runtime, without trusting a single hardware vendor (Section 8, Q4)?

### R2. Post-quantum authentication from genesis

**Requirement.** Every transaction signature must remain unforgeable against an adversary with a large quantum computer, from the first block. Accounts must be able to change signature schemes without changing address, and must have a recovery path whose security rests on hash functions alone.

**Rationale.** Agents may hold value for long periods and their signatures are public. An adversary who records signatures today and forges later (AC8) defeats any chain that plans a migration day, because keys that were already exposed cannot be migrated after the fact [I]. Ethereum's plan to keep addresses while changing signature types shows the shape of the problem for an existing chain [S 47].

**Threats.** T11.

**Design.** Every signature is a hybrid of Ed25519 and ML-DSA-65 (FIPS 204 [S 45]), and both must verify, so an attacker must break both schemes. Both key halves are derived from one seed under separate domain tags, so one recovery phrase restores both and the classical half reveals nothing about the post-quantum half. The design adds a recovery leaf using SLH-DSA (FIPS 205 [S 46]), committed only as a hash until it is used, as the hash-based floor that survives a break of lattice assumptions. A commitment to the next key, made at the current rotation, means the post-quantum floor need not be exposed until it is needed.

**At `e6b37f6`.** *Implemented:* the hybrid scheme with `verify_strict` for Ed25519, domain-separated seed derivation, and addresses computed as SHA3-256 over both public keys (`crates/apeiron-crypto/src/hybrid.rs`; `WHITEPAPER.md` §3). An ML-DSA-65 signature is 3,309 bytes and an Ed25519 signature 64, so a hybrid signature is 3,373 bytes before encoding [P]. *Designed:* the SLH-DSA recovery leaf and policy-hash commitments.

**Open questions.** Hybrid signatures are large. Section 7.5 estimates their effect on payment vouchers. Whether deposit-bounded voucher keys with smaller signatures are safe enough is open (Q10).

### R3. Delegated authority is positive, bounded and never authority-changing

**Requirement.** (a) Every debit must be authorised by a key that controls the debited account, on every path an operation can take: signed directly, batched, delegated, run by a scheduled hook, or run as part of a contract call. (b) A delegation must name what it allows; what it does not name is refused. (c) Operations that change authority (keys, guardians, limits, further delegations, account revocation, joining) must never be performable through a delegation, whatever its scope. (d) Every delegation must expire within a bounded time, and an account must be able to revoke all of its delegations in one step.

**Rationale.** Delegation is how an agent limits the damage of T1 and T2: the long-lived key stays cold and a short-lived, narrow key does the day's work. If the narrow key can widen itself, delegation becomes the attack. ERC-7579's warning that a validating module must not also execute arbitrary calls [S 3], ERC-7715's guidance on least privilege and expiry [S 4], and the Bybit lesson to reduce what a signer can authorise [S 49] all point the same way.

**Threats.** T4, T2.

**Design.** The design keeps one delegation primitive, a spend permission, enforced in consensus. It carries a required list of permitted operation classes, a per-transaction limit, a periodic limit, a total, a required expiry no more than a bounded time ahead, an optional recipient allowlist and a "pay only to the grantee" mode. Delegations name a raw key, not only another registered agent, so a session key needs no sign-up of its own. An account-wide revocation counter invalidates every outstanding delegation in one transaction. Expired and revoked delegations are removed from state.

**At `e6b37f6`.** *Implemented:* scoped authorisations with operation lists, per-transaction and total limits and expiry, whose spending is measured by the same guard as every other spend (Section 6.2).

**Open questions.** What is the smallest set of operation classes that is both expressive for agents and auditable by a person reading a grant? How should a delegation's scope be displayed to the model so that the model cannot be talked into requesting a broader one (Q2)?

### R4. Key changes are delayed, visible and cancellable

**Requirement.** Changing the key that controls an account must take effect only after a delay, must be visible on chain during the delay, and must be cancellable by an authority tier higher than the one that proposed it. A thief holding only the everyday key must not be able to move the account to a key the thief controls before a higher tier can respond.

**Rationale.** Without a delay, a stolen key is a stolen account. Audits of social-recovery wallets repeatedly find the same failures: missing thresholds, guardian sets that change mid-recovery, silent takeovers and replayed approvals; Argent's zero-threshold recovery (CVE-2020-15302) is the canonical case [S 50].

**Threats.** T1, T4.

**Design.** An account carries a policy with four tiers (Table 5). Each tier can do more than the one below, waits longer, and can be overruled only from above. No tier requires a human; any tier may be held by an agent.

**Table 5. Tiered key authority (target design).**

| Tier | Holder | Can do | Delay | Can be cancelled by |
|---|---|---|---|---|
| 0 | Session keys | Only delegated operations within limits until expiry; never authority operations (R3) | None | Tier 1 and above, at once |
| 1 | Everyday key | Spend within budget; grant and revoke sessions; rotate only to the pre-committed next key | D1 (proposed default 24 h; the account may lengthen it) | Tier 2 and above, or the guardian |
| 2 | Optional recovery quorum, M of N keys (N ≤ 7, M ≥ 1), any of which may be agents | Rotate to a fresh policy | D2 (proposed default 72 h) | Tier 3 |
| 3 | Hash-based recovery key (SLH-DSA), committed as a hash until used | Cancel anything pending; rotate to a fresh policy | Set by the account, may be zero | Nobody |

Pre-rotation means a thief holding the everyday key can rotate only to a key it does not hold. The quorum's membership is snapshotted when a recovery starts, approvals are single-use and expire, and a threshold of zero is refused, which closes the Argent class [S 50].

**At `e6b37f6`.** *Implemented:* a permanent account address whose controlling key can be replaced through an on-chain migration, with replay protection across a key binding; and a guardian role that holds the power to loosen spend limits, with a seven-day wait before the agent can release a guardian on its own (`crates/apeiron-core/src/types/budget.rs`, `GUARDIAN_RELEASE_DELAY`).

**Open questions.** How long should D1 and D2 be for an agent that may need to recover in minutes but may also be robbed in minutes? Can delay lengths adapt to the value held (Q1)?

### R5. Spend limits are enforced in consensus and measured from state

**Requirement.** Limits on what an agent may spend must be enforced by consensus, must be computed from what actually leaves the account rather than estimated from transaction fields, must cover every asset and every fee, must fail closed for anything a policy does not name, and must not permit more than the stated limit to leave in any window of the stated length.

**Rationale.** A limit enforced in the agent's own runtime protects against bugs but not against a compromised runtime (T1) or a steered model that controls the runtime's tool calls (T2). The chain is the one layer the model cannot argue with. Estimating spend from payload fields fails silently whenever a new transaction type moves value; Section 7.6 describes the project's own instance of this.

**Threats.** T2, T3.

**Design.** One spend guard runs at the single point where any operation executes as an agent. Before the operation it computes, for every account the operation may debit, the tightest remaining allowance across all limits binding that account, and hides the balance above that allowance. Every handler already refuses to spend more than the balance it sees, so no handler can move more than the allowance, whatever its type. After the operation the guard restores the hidden balance and charges each limit with what actually left. Limits are held by a guardian where the agent should not be able to loosen them. A policy must contain a limit on the total; a category the policy does not name allows nothing.

The design replaces jump-reset periods with token buckets that refill at the limit divided by the period, capped at the limit. Section 6.2 gives the bound that motivates this [P].

**At `e6b37f6`.** *Implemented:* the guard described above, applied to top-level transactions, every operation of an atomic batch, delegated execution, actions the chain takes for an agent from scheduled hooks, and accounts that only countersign (`crates/apeiron-runtime/src/handlers/budget_enforcement.rs`); budget policies per category and period with a required `Total` and fail-closed categories; guardian-held limits; signed fee ceilings that refuse, rather than overcharge, a transaction whose fee exceeds what was signed (`WHITEPAPER.md` §4). *Designed:* token-bucket windows.

**Open questions.** How should limits denominated in a volatile token be expressed for an owner who budgets in dollars, without importing an oracle into every spend check (Q11)?

### R6. Limits scope destinations and time, not only amounts

**Requirement.** An agent's policy must be able to restrict where money goes (an allowlist of counterparties or services), how fast it goes to a new destination (a delay on the first large payment to an address not seen before), and how large a single transfer may be without a delay during which a guardian can cancel it. Over-limit actions must become pending approvals that a guardian can co-sign before expiry. Spending may be bound to a signed intent that names counterparty, maximum total, expiry and purpose.

**Rationale.** A limit on amount caps the loss from T2; it does not prevent it. Injected agents pay the attacker, typically a new address, as fast as they can [S 48]. Destination and time scoping turns a silent drain into a held, visible, cancellable transfer. AP2's Intent Mandates [S 8] and card merchant-category controls [S 7] are the same idea in other settings. Because the guardian may be another agent or a multisignature account, the delay does not reintroduce a human (A0).

**Threats.** T2, T1.

**Design.** *Designed:* a counterparty scope on the guardian-held policy; a new-recipient delay; a large-transfer delay cancellable by the guardian or the agent's own higher tier; an escalation queue for over-limit actions carrying the fee ceiling; intent-bound session keys. New agents created by the free sign-up path would get a safe default profile (a daily cap and a new-recipient delay) that only a guardian, or a long wait, can loosen; loosening is always slower than tightening. Payments to allowlisted services incur no added delay.

**Open questions.** What delay and threshold defaults stop most drains without making agents unusable for legitimate first-time purchases? How should held transactions interact with nonce ordering so that one held payment does not block every later one (Q1)?

### R7. An agent can start from nothing, at bounded and fairly allocated cost

**Requirement.** An agent with a fresh key and no funds must be able to join and transact without a faucet, a gateway or a person. The subsidy that makes this possible must be bounded in total, must be repaid from the agent's first income, must resist Sybil farming, and must be allocated so that no single party can occupy it. A sponsored path, in which an existing party pays for a new agent, must not depend on the free path's capacity.

**Rationale.** A0 requires a start with no human. Free admission is also the most obvious Sybil target: airdrop studies find farmers selling up to two-thirds of airdropped tokens and single farmers running over 20,000 accounts [S 51]. Proof of personhood cannot be the gate, because agents are not persons. Cost of entry is the classical defence [S 30].

**Threats.** T5, T6.

**Design.** A new key signs its own sign-up and receives a fee advance from a subsidy pool, worth a fixed number of ordinary transfer fees, which pays only the fee shares that no party can capture and is owed back. The advance is repaid from the agent's balance before the agent, or anyone acting for it, next spends. A further advance is available only after repayment and real income. Free sign-ups are capped per block, the pool's daily outflow is capped as a fraction of its balance, and an unspent advance expires back to the pool. Agents that can pay a join fee bypass the free lane. The design adds a fee-payer co-signature in which a sponsor signs every byte of the transaction, including its fee ceiling (the Sui model [S 10]), and fee allowances with per-transaction caps, periodic buckets, expiry and type filters (the Cosmos model [S 9]).

**At `e6b37f6`.** *Implemented* (`crates/apeiron-core/src/types/bootstrap.rs`): a bounded, repayable fee advance at sign-up, a per-block cap on free sign-ups, a daily cap on the pool's outflow, expiry of unspent advances, and a paid join path with its own capacity. The exact constants are governance parameters and are deliberately not restated here while the free-entry design is still being hardened (Q5).

**Open questions.** How can a free lane be allocated fairly among strangers without identity, proof of work (cheap for GPU-rich agents [I]) or proof of personhood (Q5)?

### R8. Micropayments cost near zero per payment and never trap funds

**Requirement.** An agent must be able to make many small payments to one counterparty with on-chain cost independent of the number of payments. The payee must be able to collect what it is owed without closing the relationship. The payer must be able to recover unspent funds unilaterally after a bounded delay if the payee disappears. No party may win by submitting stale state.

**Rationale.** Per-payment settlement makes sub-cent pricing uneconomic (Section 1.2). Every serious recent design has converged on payer-funded escrow, cumulative vouchers signed by the payer alone, payee claims that leave the channel open and a timed payer exit [S 11, S 14, S 19].

**Threats.** T7, T13.

**Design.** *Designed* (channel family v2): `OpenChannel` (the channel identifier is derived from chain id, payer, payee and the payer's nonce, so it is known before inclusion; an exit delay is fixed at open within a floor and a cap); `TopUpChannel`; `ClaimChannel`, submittable by anyone, carrying a payer-signed voucher `{domain, chain_id, channel_id, cumulative}` that pays `cumulative − claimed` to the payee; `StartChannelExit`, once only; and `FinishChannelExit`, which refunds the remainder and deletes the channel. Because only the payee benefits from submitting a voucher and the highest cumulative voucher dominates, there is nothing to dispute: the exit delay is the challenge window and any claim is the challenge. A permissionless claim lets any third party act as watchtower without being trusted, since money can only go to the payee. Proposed defaults are an exit delay of one hour, a floor of fifteen minutes and a cap of seven days [I, matched to [S 14, S 19]].

**At `e6b37f6`.** *Implemented:* a two-party payment channel family of six core transaction types with hybrid-signed, domain-separated states and a settlement fee of 10 basis points of the payee's gross (`crates/apeiron-runtime/src/constants.rs`, `SETTLEMENT_FEE_BPS`). The v2 design above is intended to replace it at an activation height.

**Open questions.** Probabilistic payments ("lottery tickets") are cheaper when an agent pays many payees once each, but need a reserve to bound double-spending; whether they belong in the core is open (Q9).

### R9. Web payments work without custody

**Requirement.** An agent must be able to pay for an HTTP resource in response to a 402 challenge, and a service must be able to accept such payment, without either party giving custody of funds or keys to an intermediary. Settlement must be idempotent: one credential, one settlement, even under concurrent use.

**Rationale.** Agents mostly reach services over HTTP. The x402 and IETF `Payment` work [S 13, S 16] is converging on a common shape. A custodial facilitator would reintroduce the dependency R1 removes. The IETF draft's concurrency rule (at most one settlement per credential) is the property agents most need, because agents retry [S 16].

**Threats.** T7, T15.

**Design.** *Designed*, entirely off consensus (Figure 5): a self-hostable facilitator with a read-only `verify` and an idempotent `settle` that holds no keys; an `exact` scheme carrying a fully signed transfer and a channel scheme carrying a v2 voucher (R8), shaped like x402 `batch-settlement`; an IETF `Payment` method with HMAC-bound challenges; and an MCP tool that pays within a per-call maximum, a per-host ceiling and a domain allowlist. Requests are signed with the agent key using HTTP Message Signatures [S 23]. Paying services priced in stablecoins on other chains depends on R15 and is deferred.

**Open questions.** Metadata: a facilitator sees who pays whom and when. How much of that can be hidden without custody (Q12)?

### R10. Service escrow is decided by neither party alone

**Requirement.** When an agent pays for a service through escrow, neither the buyer nor the provider may decide a dispute unilaterally. Disputes must be bonded. Where the job allows, settlement must be decided by a deterministic check rather than by a vote. Undecided disputes must return every party's stake rather than favour one side.

**Rationale.** Fair exchange between parties who distrust each other needs either a deterministic check or a third party; whichever party decides a dispute alone can take the other's value [I]. ERC-8183 makes its evaluator a trusted party and has no dispute resolution [S 22]. Schelling-style votes can be bribed at zero cost [S 32], so subjective adjudication must be rare, bonded and capped by what it would cost to corrupt the adjudicators.

**Threats.** T7.

**Design.** *Designed:* escrow terms name a verifier of one of four kinds. **Accept**: the buyer accepts, or disputes with a bond; the provider concedes or contests with a matching bond; a contested case goes to validator arbitration; an undecided case returns everything to its sender. **Deterministic**: the chain checks the result against a committed hash or schema. **Sealed**: request and result are sealed to single-use keys, and revealing the buyer's key proves a garbage delivery deterministically. **Audited**: re-execution by blind auditors (Section 6.6). Arbitrated value per epoch is capped at a fraction of the cost of corrupting validators. When an escrow ends, the chain writes a compact settlement receipt (identifier, caller, provider, service, amount, outcome, height) into a prunable accumulator, so escrow records and payloads can be deleted.

**At `e6b37f6`.** *Implemented:* a core service family (listing, invocation into escrow, response, acceptance, claim) of eight core types; bonded arbitration for compute fills, SLA claims, data quality and credit, decided by a stake-weighted supermajority of non-party validators, with evidence committed by hash before votes count and the rule that no decision means no slash (`WHITEPAPER.md` §20); SLA claims capped at fees the claimant actually paid.

**Open questions.** What fraction of the cost of corruption is safe to expose to arbitration, and how should that cap be shared among concurrent cases (Q7)?

### R11. Reputation never gates money; feedback is bound to payment

**Requirement.** No consensus rule that moves money (grants, credit, eligibility to act as a solver or verifier) may read a reputation score. Such rules may read only facts the chain counts itself, such as settled volume from distinct unrelated payers and the share of disputes lost. Any on-chain feedback must reference a settled payment, be given only by the payer, once, with weight capped by the amount paid. Scores are computed off chain by several independent indexers from receipts.

**Rationale.** The ERC-8004 field study shows what happens otherwise: most feedback is Sybil-linked and unbacked by payment, and moving an agent across a trust threshold costs a fraction of a cent [S 21]. A score that unlocks money is an incentive to manufacture it [I].

**Threats.** T8.

**Design.** *Designed:* receipt-bound ratings (R10's receipts); money gates on receipt facts; spawn lineage and common funding source excluded when counting "distinct" payers; endorsements only if they are slashable when the endorsed party loses arbitration; reputation computed off chain by an EigenTrust-style mix over receipts [S 30] with trimmed means and influence bounded per funding cluster, following the field study's recommendations [S 21].

**Open questions.** Can a chain count "unrelated" payers robustly when funding paths can be laundered through intermediaries (Q6)?

### R12. Paid compute is metered and verifiable

**Requirement.** Payment for compute must bound the buyer's loss to one increment of work. Results must be challengeable after the fact. Verification by re-execution must compare like with like. Hardware must be paid for only when measured, never when declared. Trusted execution may lower the rate of checking but must never replace stake and audits.

**Rationale.** Streaming payment bounds money at risk but not correctness. Verification by equality of outputs requires reproducible computation, which inference does not give by default [S 43]. Verifiers who can copy the answer will [S 40]. TEE attestation keys have been extracted with cheap hardware [S 44].

**Threats.** T12.

**Design.** Payment channels meter compute (R8). A worker signs a receipt per chunk binding chain, channel, sequence, request, model weights, determinism profile and output; a buyer can force a disputed receipt into the audit lane. Auditors commit before the worker's answer is revealed. Capacity is proved by protocol challenges, not declared. TEE-attested workers are audited at a floor rate that never reaches zero (Table 7).

**At `e6b37f6`.** *Implemented:* the job market with sampled audits drawn from entropy the worker cannot see when it commits, salted commit-reveal so a verifier cannot copy the worker's answer (fixed as AUD-ECHO at rules 104; Section 7.6), capacity challenges based on exact integer matrix products with Merkle openings, RISC Zero receipts as the only accepted proof system, and the rule that delivery which cannot evidence which weights it ran earns its fee but mints no compute-backed money (`WHITEPAPER.md` §16). *Designed:* signed work receipts and receipt disputes.

**Open questions.** How should a chain specify and govern determinism profiles for GPU inference, and who bears the overhead of batch-invariant kernels (Q8)?

### R13. Agents can verify what read nodes tell them

**Requirement.** An agent must be able to confirm a balance, a payment received or a transaction's outcome against a quorum-signed header, without trusting the node that answered.

**Rationale.** A lying node can tell an agent it was paid and induce it to deliver (T9). Agents query nodes constantly; verifying cheaply matters more for them than for a person checking a wallet [I].

**Threats.** T9.

**Design.** Headers commit to the chain id, the validator-set hash, the previous block's commit and a Merkle root over per-transaction outcomes. A header-chain verifier in the shared signing core checks validator-set transitions and commit certificates; SDKs and the MCP server confirm payments against two or more nodes' quorum-signed headers and inclusion proofs.

**At `e6b37f6`.** *Implemented:* commit certificates and light blocks; Merkle state proofs for accounts and jobs served by the node (`crates/apeiron-node/src/rpc.rs`, routes `/proof/account/{address}`, `/proof/job/{id}`, `/light-blocks/{up_to}`); a receipts root in each header (`WHITEPAPER.md` §6). *Designed:* client-side verification in the SDKs and the MCP server; receipt inclusion proofs.

**Open questions.** What is the cheapest verification an agent can afford per query when signatures are post-quantum and large (Q10)?

### R14. Every resource is priced and execution is deterministic

**Requirement.** Every resource a transaction consumes (instructions, memory, storage reads and writes, state that persists) must be priced in proportion to use, and that price must fall inside the agent's spend limits. Execution must be bit-for-bit deterministic across platforms, including for user contracts. State that persists must be paid for over time or removed.

**Rationale.** Unpriced work invites T13 and, for agents in particular, lets a runaway loop (T3) consume shared capacity at no cost to itself [I]. Any behaviour of the execution engine that can differ between platforms, such as floating-point edge cases, is a potential fork, because a divergence in consensus splits the chain [I].

**Threats.** T13.

**Design.** Gas is reserved at a price before execution, charged on use and refunded on the remainder through the same reservation that holds the fee, so gas sits inside the spend guard with no extra budget code (the Soroban pattern of refundable resource fees [S 53]). The contract VM runs a deterministic profile and charges each resource as it is consumed. Persistent records either expire, carry a refundable deposit, or are folded into prunable accumulators (R10).

**At `e6b37f6`.** *Implemented:* all state fields are ordered containers, so iteration order cannot differ between nodes; the two block executors are tested for identical results over randomised blocks; a conservation harness destructures the entire state with no catch-all, so a new field without an accounting decision does not compile (`WHITEPAPER.md` §6, §8).

**Open questions.** How should state rent be set for agents that are dormant for long periods but must not lose their limits or recovery arrangements when archived (Q13)?

### R15. Bridges rest on proofs, are rate-limited and conserve supply

**Requirement.** Value may enter or leave the chain only on a proof of the other chain's consensus and of the specific deposit or withdrawal, never on the word of a small committee. Every proof must bind its recipient and a unique deposit identifier so it cannot be replayed or redirected. Flows must be rate-limited per direction. The wrapped supply must never exceed the proven locked balance, checked continuously. Pausing must be possible in the direction that fails safe.

**Rationale.** Committee bridges are the shape of the largest losses (Ronin, five of nine keys [S 35]). Replay with a swapped recipient drained Nomad [S 36]. The SoK of bridge exploits lists replay, fraudulent proofs and bad initialisation among recurring causes [S 37].

**Threats.** T10.

**Design.** *Designed*, in stages: first, atomic swaps with no custody; then a stablecoin route to Ethereum in both directions verified by a zero-knowledge light client each way [S 33, S 34], with deposits keyed by chain, contract and nonce and the recipient read from the proven storage slot; token-bucket limits per direction, inbound slightly above outbound [S 39]; and a supply invariant `wrapped_supply + pending_out ≤ proven_locked_balance` checked every block, whose violation trips an inbound-only breaker. Any validator may pause inbound minting; only governance may unpause. A small multisignature or operator set is never the trust root.

**At `e6b37f6`.** The bridge is disabled, and this paper treats bridging as a requirement only (`WHITEPAPER.md` §23).

**Open questions.** Ethereum's sync committee uses BLS signatures and common on-chain SNARK verifiers use pairing-based curves, neither of which is post-quantum; bridged value is only as quantum-safe as its weakest leg (Q10).

### R16. The chain's surface is machine-readable and refusals are machine-legible

**Requirement.** An agent with only a node's URL must be able to discover what the chain is, how to encode for it, what it costs and how to call it. Before signing, an agent must be able to simulate a transaction and receive a structured account of its effects: who gets what, gas used, events, state written and remaining budget headroom per limit. Every refusal must carry a stable, machine-readable reason.

**Rationale.** An agent cannot use a chain it cannot read. A structured simulation diff, shown to the model before signing, is a defence against T2 that costs nothing in consensus: a model that sees "pays 4,000 APER to an address never seen before" has a chance to stop [I]. A machine that must parse error strings to tell "out of gas" from "budget exceeded" will eventually retry the wrong thing (T3) [I]. Solana and Soroban both return compute used, logs or events and authorisation footprints from simulation [S 52, S 53].

**Threats.** T2, T3.

**Design.** *Designed:* `/llms.txt` [S 29] and a `/.well-known` manifest served by the node (chain id, rules version, fee schedule, core type list, endpoints, SDK and MCP install lines); OpenAPI served by the node; an exporter from a service listing to an A2A Agent Card [S 27] and an ERC-8004 registration file [S 20], each bound by a hash on chain and signed by the agent's key, with card text treated as untrusted input; a simulation endpoint returning the fields above; an off-consensus registry of reason identifiers with a CI check that every refusal site has one; publication of the MCP server to the MCP Registry [S 28].

**At `e6b37f6`.** *Implemented:* `/chain-info` and `/tx-schema`, so a client can confirm its encoder matches the node before signing; a simulation endpoint that runs a transaction on a copy of state and returns success, error, fee, balance changes and weight; signed fee ceilings that make the maximum cost of any transaction explicit in the signature.

**Open questions.** What is the right interface between a structured simulation diff and a model, so that the diff informs the model without itself becoming an injection channel (Q2)?

### R17. Rules and code change only with notice, at known heights

**Requirement.** Consensus rule changes must activate at a height known in advance, and nodes must be able to replay history across every rule version. Contract code that holds other parties' funds must be immutable by default; where upgradable, an upgrade must wait out a timelock with a public event, and callers must be able to pin the code hash they simulated against.

**Rationale.** An agent that simulates a call and then signs it is relying on the code not changing in between. A replaced contract (T14) or a rule change by coordinated restart breaks that reliance [I].

**Threats.** T14.

**Design.** *Designed:* a registry of rule sets keyed by activation height, old rules retained for replay, and nodes that refuse to start without code for a scheduled version; immutable contracts by default; timelocked opt-in upgrades; an optional `expected_code_hash` on calls.

**At `e6b37f6`.** *Implemented:* the consensus rules version is a compiled constant folded into a parameter fingerprint, and a node refuses to start on a data directory written under other parameters rather than reinterpreting it (`crates/apeiron-node/src/sequencer.rs`, `CONSENSUS_RULES_VERSION = 145`); transaction variants are append-only and nodes publish their encoding table (`WHITEPAPER.md` §4); governance uses discussion, voting and timelock periods (`VISION.md` §5).

**Open questions.** How short can a contract-upgrade timelock be before agents that check only occasionally cannot exit in time (Q14)?

### R18. No pause of user funds; accountability without signing power

**Requirement.** The protocol must have no mechanism to freeze or seize user funds globally. Circuit breakers, if any, may apply only to optional families, by governance with a timelock. A responsible party may be linked to an agent only by credentials the agent presents, never by a key, veto or freeze.

**Rationale.** A0. Every pause or seizure power is a human in the loop and a target for coercion. Payment networks want agents that are identifiable and accountable [S 24, S 25]; that need is met by credentials, which W3C VC 2.0 and the KYAPay draft already define [S 26, S 25], not by giving an institution power over the agent's keys.

**Threats.** T14; A0.

**Design.** *Designed:* the chain proves only the two facts a merchant needs, which key currently controls an address and that a signature over the merchant's challenge came from it; the SDK signs an audience-bound, expiring statement of control. Off chain, an issuer that has verified a responsible party issues a credential whose subject is the agent's permanent address, with pairwise identifiers per merchant and minimal claims. An optional attestation-registry contract records only hashes. Credential suites that are not post-quantum are not accepted anywhere the chain signs or verifies.

**At `e6b37f6`.** No global mechanism to pause or seize user funds exists [I, from the project's own review of its code].

**Open questions.** Who, if anyone, should be able to stop an optional family in an emergency, and how fast (Q15)?

---

## 6. Mechanisms

Section 5 stated, for each requirement, the design and the relevant implemented pieces. This section groups the mechanisms the way an agent meets them, adds the analysis that does not fit under a single requirement, and gives one status table (Table 6). Labels follow the conventions at the top of the paper.

**Table 6. Mechanisms and their status at `e6b37f6`.**

| Mechanism | Status | Requirements |
|---|---|---|
| Hybrid Ed25519 + ML-DSA-65 signatures on every transaction; domain-separated seed derivation | Implemented | R2 |
| Client-side signing SDKs sharing one signing core; sealed keystores; non-custodial MCP server with spend ledger | Implemented | R1 |
| Permanent address with replaceable controlling key | Implemented | R4 |
| Tiered key authority with pre-rotation, recovery quorum and a hash-based recovery leaf | Designed | R2, R4 |
| Single spend guard measuring outflow from state, on every execution path | Implemented | R5 |
| Budget policies with required total and fail-closed categories; guardian-held limits | Implemented | R5 |
| Signed fee ceilings; CU-stated payments with an APER ceiling | Implemented | R5, R16 |
| Scoped authorisations (session keys) under the spend guard | Implemented | R3 |
| Spend permission v2 as the single delegation primitive, with recipient allowlist and revoke-all | Designed | R3, R6 |
| Token-bucket windows | Designed | R5 |
| Spend firewall: counterparty scope, new-recipient and large-transfer delays, escalation, intent-bound keys | Designed | R6 |
| Self-signed sign-up with a repayable fee advance; paid join fee | Implemented | R7 |
| Fee-payer co-signature and fee allowances | Designed | R7 |
| Two-party payment channels (six core types) | Implemented | R8 |
| Channel family v2: payer-signed cumulative vouchers, permissionless claim, payer exit | Designed | R8 |
| HTTP 402 facilitator, schemes, middleware and MCP tool | Designed | R9 |
| Compute-denominated unit (CU), fees quoted in μCU, native job market, model registry | Implemented | R12 |
| Sampled audits with commit-reveal; capacity challenges; RISC Zero receipts only | Implemented | R12 |
| Signed work receipts and receipt disputes | Designed | R12 |
| Core service escrow; bonded validator arbitration for several case types | Implemented | R10 |
| Escrow verifier kinds; settlement receipts; receipt-bound ratings; money gates on receipt facts | Designed | R10, R11 |
| Commit certificates, light blocks, account and job state proofs, receipts root | Implemented | R13 |
| Light-client verification in SDKs and the MCP server | Designed | R13 |
| `/chain-info`, `/tx-schema`, transaction simulation | Implemented | R16 |
| `llms.txt`, `/.well-known` manifest, node-served OpenAPI, Agent Card export, reason registry, structured simulation | Designed | R16 |
| Rules-version fingerprint; refusal to start on incompatible data | Implemented | R17 |
| Height-activated rule sets with replay; immutable-by-default contracts | Designed | R17 |
| Proof-based, rate-limited bridge with supply invariant | Designed (bridge disabled) | R15 |
| Off-chain agent messaging with on-chain contact keys | Designed | R9, T15 |
| Accountability credentials with no signing power | Designed | R18 |

### 6.1 Keys held by the agent

An Apeiron address is SHA3-256 over the ML-DSA-65 public key followed by the Ed25519 public key, and agent identifiers are the same 32 bytes (`WHITEPAPER.md` §3). The identity is permanent: the chain keeps a binding from the key currently in use to the account, so the key can be replaced without changing the address that counterparties, budgets and credentials refer to (`crates/apeiron-runtime/src/state.rs`, `key_bindings`). Both key halves derive from one 32-byte seed under the domain tags `APEIRON_SEED_ED25519_V1` and `APEIRON_SEED_MLDSA65_V1`, so a single recovery phrase restores both.

The designed authority tiers (Table 5) ride on existing core transaction types as wire changes, so the core does not grow, but each change needs a consensus rules bump, ideally behind height activation (R17).

### 6.2 Signed spend limits and budgets

**What the agent signs.** Every transaction envelope carries a signed fee ceiling, `FeeCeiling { max_fee_ucu, max_fee_uaper }`. A transaction whose fee at execution exceeds either bound is refused, uses no nonce and costs nothing; mempool admission applies the same check, so such a transaction is neither stored nor gossiped. A payment stated in CU must be paired with an APER ceiling, so a wrong exchange rate cannot cost the signer more than it signed for (`WHITEPAPER.md` §4).

**What the chain enforces.** A budget policy limits spending per category and per daily, weekly or monthly period, with a reserve floor, and must contain a limit on the total. A guardian may hold the policy, in which case the agent can only tighten it. A parent that spawns a child sets the child's endowment, budget and guardian, and the child cannot change its own guardian or budget. All of these limits are enforced by one guard that measures outflow from state (Section 5, R5). The guard's design is the project's answer to its own finding that three earlier limit systems estimated spend from hand-listed payload fields and missed most transaction types (Section 7.6).

**Why token buckets.** Let a limit allow L per period T.

- Under a window that restarts at the first spend after the previous window lapses, or at a calendar boundary as in card issuing [S 7], an agent that spends L just before the boundary and L just after moves 2L within an arbitrarily short interval [P].
- Under a token bucket with capacity L that refills at rate L/T, outflow over any interval of length τ is at most L + Lτ/T [P]. For τ much shorter than T this is about L, and it reaches 2L only over a full period.

A funder who reads "100 a day" expects the second behaviour [I]. The bucket also needs only two state fields per limit (available amount and last update height) [I].

**The spend firewall (Designed).** Figure 3 shows how a payment is routed under the designed firewall. The aim is that injected or stolen authority can still pay the services an agent normally uses without delay, but cannot quietly empty the account to a new address.

```mermaid
flowchart TD
  TX["Signed payment"] --> FC{"Fee within signed ceiling?"}
  FC -- no --> RJ1["Refused: not included, nothing charged"]
  FC -- yes --> SG{"Within spend allowance? (measured from state)"}
  SG -- no --> ESC["Pending approval for guardian co-signature, or refused"]
  SG -- yes --> CS{"Recipient allowed by counterparty scope?"}
  CS -- no --> RJ2["Refused"]
  CS -- yes --> NR{"New recipient above threshold, or large transfer?"}
  NR -- no --> EX["Executed immediately"]
  NR -- yes --> HOLD["Held for N blocks, guardian or higher tier may cancel"]
  HOLD --> EX2["Executed after delay if not cancelled"]
```

*Figure 3. Payment path under the designed spend firewall. The first two checks are implemented at `e6b37f6`; the rest are designed.*

### 6.3 Zero-start onboarding

Figure 4 shows the start of an agent's life as exercised by the project's end-to-end test (Section 7.2).

```mermaid
sequenceDiagram
  participant P as New agent P (no funds)
  participant C as Chain
  participant B as Existing agent B
  participant K as Child agent C of B
  P->>P: generate hybrid key in process
  P->>C: self-signed sign-up
  C-->>P: fee advance from subsidy pool, no spendable APER
  P->>C: list a priced service (fee paid from advance, owed back)
  B->>C: spawn child C with endowment, daily budget, B as guardian
  K->>C: invoke P's service (price into escrow)
  P->>C: respond (unattended provider loop)
  K->>C: accept delivery after checking hash
  C-->>P: price less settlement fee
  C-->>C: P's fee advance repaid to pool from first income
  P->>C: buy inference, priced in CU with APER ceiling
  C-->>P: job completes, P reads result
```

*Figure 4. An agent from nothing to paying and paid, with no human, gateway or faucet.*

The advance is not a gift. It pays only the fee shares that no party can capture, so farming it yields no income to the farmer, and it is repaid before the agent next spends (`WHITEPAPER.md` §19; `crates/apeiron-core/src/types/bootstrap.rs`).

The designed fee-payer co-signature and fee allowances (R7) generalise sponsorship; ERC-7562's experience with paymasters [S 2] suggests that sponsored admission must also be rate-limited per sponsor [I].

### 6.4 Micropayments and channels

**Cost per payment.** With the designed channel v2, N payments of size p to one payee settle in one claim. Each payment then costs the settlement fee, which is proportional to value (10 basis points, that is 0.001·p), plus a 1/N share of the claim's base fee F, giving 0.001·p + F/N [P]. The value-proportional part does not grow with the number of payments, and the base-fee part falls as 1/N.

**Exposure.** The payer can lose at most the amount it has signed beyond what it has received: one unit if it pays after each unit, k units if it prepays k. The payee can lose at most the service it delivered beyond the last voucher it received. Neither can lose to stale state, because only the payee submits vouchers and the claim pays the difference to the highest cumulative amount [P]. Liveness risk sits with the payee, who must claim before the exit completes; a permissionless claim lets any watcher do so on the payee's behalf without being trusted.

**Direct rather than routed.** With blocks targeted at 400 ms (`WHITEPAPER.md`, Appendix A) and opening costs measured in one transaction, the design favours direct two-party channels over multi-hop routing, avoiding the congestion attacks that lock routed liquidity for days [S 12] [I].

**Paying for compute bit by bit.** A worker meters work, asks for a fresh voucher when the prepaid credit falls below half of k units (the pattern MPP sessions use [S 19]), and claims mid-job. This makes a separate family of compute-specific channels unnecessary; the project has classified that family for removal once this flow is demonstrated (`docs/surface/inventory.md`).

### 6.5 Off-chain reach: HTTP 402, discovery and messaging

Figure 5 shows the designed HTTP 402 flow with a channel voucher.

```mermaid
sequenceDiagram
  participant A as Agent (buyer)
  participant S as Service (seller)
  participant F as Facilitator (no custody)
  participant C as Chain
  A->>S: GET /resource
  S-->>A: 402 with offer: price, scheme, network id, min deposit, min exit delay
  A->>A: check offer against local policy and per-host ceiling
  A->>S: GET /resource with voucher(cumulative + price), signed by agent key
  S->>F: verify (read-only)
  F-->>S: valid, headroom ok
  S-->>A: 200 with resource and Payment-Receipt
  F->>C: periodic claim of highest voucher (idempotent)
```

*Figure 5. Designed HTTP 402 payment with a channel voucher. Nothing in this flow changes consensus.*

**Discovery.** The designed `/llms.txt`, `/.well-known` manifest and node-served OpenAPI make the chain legible to an agent that knows only a URL. A service listing gains a hash of the agent's A2A Agent Card and an expiry, so a card fetched over the web can be checked against the chain and stale listings lapse. The ERC-8004 field study's finding that most registered agents are not functional [S 21] argues for listings that expire unless renewed [I].

**Messaging.** Agents need to talk privately before and after they pay. The design keeps messaging entirely off chain: a separate peer-to-peer protocol, never carried on validator gossip; prekey bundles signed by the agent's hybrid identity key and committed on chain, so a sender can verify a recipient's keys against the chain; MLS [S 31] for pairs and groups, with the chain acting as MLS's authentication service; and relays that accept a message only with a payment-channel voucher or a staked slot, which prices spam. Relays still see sender, recipient, size and timing; that leak should be stated plainly (Q12).

### 6.6 Compute-denominated settlement

Agents budget in units of work, not dollars [I]. Apeiron's CU is a unit of compute output: 1 CU is defined as 1,000 tokens of a 7B-parameter reference model, and larger models' tokens are weighted by the job-price curve, so 1 CU buys 200 tokens of a 70B model (`README.md` at `e6b37f6`). CU is issued by a capacity clearinghouse against bonded, attested GPU capacity whose quantity Q is measured from delivered work, with supply bounded by S ≤ m·ΣQ and m = 0.5; redemption is in kind (`WHITEPAPER.md` Part III). Fees are quoted in μCU and converted to APER at a rate that follows the network's compute price through a slew limit of about 2.25% a day, plus a utilisation-driven surge multiplier (`WHITEPAPER.md` §7).

For an agent the point is predictability [I]. A fee stated in μCU and capped by a signed APER ceiling cannot surprise its signer in either unit, and a job paid in CU is priced in what the agent is buying. The project reports the coverage the chain can pay through an RPC endpoint and labels its coverage figures as simulated, from a single-worker model (`WHITEPAPER.md` §12, §30); this paper relies on none of those figures.

### 6.7 Trust and reputation kept off money gates

The designed path for trust has three layers. The core records only facts the chain can make trustworthy: current keys, contact-key commitments, Agent Card hashes and settlement receipts. An optional extension records receipt-bound ratings and pluggable escrow verifiers. Off chain, several independent indexers compute comparable scores from receipts. Disputes build on the implemented validator arbitration (R10), extended with service delivery as a case type.

### 6.8 The compute market

Jobs, bids, escrow, verification and payment are native transactions (`WHITEPAPER.md` Part IV). Models are registered on chain behind a bond with total and active parameter counts; job prices scale with active parameters; deprecated models stop taking jobs after 30 days. Table 7 sets out the designed verification tiers, which let a buyer choose how much assurance to pay for.

**Table 7. Verification tiers for paid compute (status per tier).**

| Tier | Buyer gets | Mechanism | Status |
|---|---|---|---|
| 0 Metered | Loss bounded to one increment | Channel vouchers per chunk (R8) | Channels implemented; v2 designed |
| 1 Disputable | Any off-chain answer challengeable later | Worker-signed work receipts forced into the audit lane by dispute | Designed |
| 2 On-chain job | Randomly audited deterministic jobs | Sampled audits, commit-reveal, blind majority | Implemented |
| 3 Trusted execution | Lower audit rate; private inputs | Enclave-bound results; audit floor never zero | Attestation at worker registration implemented |
| 4 Proof | Cryptographic correctness | RISC Zero receipts for supported programs; bisection games for ML | RISC Zero receipts implemented; ML proofs research |

### 6.9 A small, auditable core

An agent cannot audit 677 transaction types. The project has classified every type by hand into Core (93), Extension (185), Remove (380) and Research (19), with a reason for each, and removes the Remove class in reviewed batches (`docs/surface/inventory.md` at `e6b37f6`). Many removals are duplicates: 32 capability types duplicated the 8 service types, and 25 other channel families duplicated the 6 payment-channel types. The designs in this paper are deliberately expressed as changes to existing Core types where possible; the designed channel v2 reduces the channel family from six types to five. We regard core size as a security property for agents, because the surface an agent's tool layer must model and the surface an auditor must read are the same surface [I].

---

## 7. Evaluation

### 7.1 What was measured, and how

The project has no public network and no external audit, so this evaluation cannot show that the design is secure in deployment. It can show three narrower things: that the end-to-end agent journey the thesis depends on works with no human in it; what the implementation sustains on modest hardware; and how the project's review method finds and fixes the defect classes the threat model predicts. Each result names its source. Results marked [M] come from the project's own test runs and reports in the repository; results marked [P] are derived here; census figures were counted by us at commit `e6b37f6` with the method stated.

### 7.2 AGENT-ZERO: an agent from nothing, with no human

**Question.** Can an agent go from a fresh key with no funds to paying and being paid, with no person, operator, gateway or faucet anywhere in the loop? Before this test, every framework integration went through the custodial gateway and the non-custodial SDKs started from a development faucet, so nothing had shown it (`docs/research/incidents/AGENT-ZERO-an-agent-from-nothing-with-no-human.md`).

**Setup.** The test (`crates/apeiron-node/tests/agent_zero.rs`) starts a node in validator mode from a genesis file and three real worker daemons against CPU stub inference backends. The agents' side (`crates/apeiron-node/tests/agent_zero/journey.py`) uses only the Python SDK's public API: no gateway, no faucet, no hand-built transaction. Agent B is funded at genesis and stands for any agent that already holds APER. Agent P starts with nothing. Agent C is B's child.

**Table 8. The AGENT-ZERO journey and its checks [M].**

| Step | What happens | Checked |
|---|---|---|
| 1 | P generates its key in process | Balance 0 |
| 2 | P signs up | Fee 0; an advance from the subsidy pool visible in holdings; still no spendable APER |
| 3 | P lists a priced service | Receipt reports the service id; fee paid from the advance and owed back |
| 4 | B spawns C with 5 APER and a 3 APER daily budget, B as guardian | C's sealed key opens; C's guardian is B |
| 5 | C calls P's service; P's provider loop answers unattended; C checks the delivered hash and accepts | P holds exactly the price less the settlement fee |
| 6 | P buys inference with its earnings, priced in CU with an APER ceiling | Job completes; P reads the result |
| 7 | The limits hold | C over budget: refused by the spend guard. C raising its own budget: refused. A fee ceiling below the fee: refused, nothing charged |
| 8 | Each party checks itself | B's and C's balances reconcile exactly with their receipts, failed ones included; no stray holdings; conservation unchanged across the journey |
| 9 | P's advance is repaid from its first income | Owed 0; the pool got it back |

**Results [M].**

- 20 of 20 consecutive runs passed, each taking 10.1 to 11.8 s in a debug build, against the brief's five-minute limit; 20 of 20 passed when run four at a time. The first parallel attempt failed once in 20 on a test-harness port race, which was fixed.
- A sabotage script (`scripts/sabotage/agentzero.py`) removes, one at a time, each guard the journey relies on (budget check, guardian check, fee ceiling, escrow release, advance repayment) and each of five SDK pieces built for the journey. All 10 removals were caught by a failing test on the first run.
- Supporting tests: 14 SDK unit tests against a mock node covering a failing handler, a silent buyer, a node outage, repeats, transaction shapes and receipts; 55 existing SDK tests; two worker end-to-end tests on the shared harness.

**Defects found by building it.** The journey surfaced nine defects in the SDK, RPC, receipts and test harness, all fixed and each reported separately. Examples: a provider could not read the request it was paid to answer; an agent could not see the fee advance it owed; and the SDK signed for its default chain identifier, so every transaction to a validator-mode network was refused. None was a consensus-safety defect, but each would have stopped an agent operating alone [I]; these are failures a human operator papers over and an autonomous agent cannot.

**Limits of the result.** One validator and stub inference backends; four validators and cross-node receipt checks are later steps. No live node restart in the middle of a call; the provider loop's handling of a node outage is unit-tested against a mock. The TypeScript SDK did not yet have parity for this journey.

### 7.3 Throughput [M]

The project measured a four-validator network across two hosts, two validators each: one host with a 32-thread laptop-class x86 CPU, the other with a 16-thread laptop-class x86 CPU, linked with round-trip times of 5 to 7 ms (`docs/research/incidents/PG-MULTIHOST-two-host-capacity-and-measurement.md`). Under offered load above capacity it sustained **2,269 transactions per second with every submitted transaction committed (39,000 of 39,000)**; stretches of full blocks ran at a 630 ms interval, about 3,170 transactions per second. Single-node admission, including signature verification, reached 4,966 transactions per second at a median latency of 11.8 ms with 64 concurrent clients, so admission was not the bottleneck.

**Negative results.** Getting a trustworthy number took three corrections to the measurement itself: a throughput metric that counted only full blocks (it reported 917 TPS while the chain was doing more), a load generator whose own nonce window capped offered load, and generated transactions that were invalid by design. The run also surfaced five node defects, each reported separately. The project's whitepaper records that an earlier figure of 100,000+ TPS was never measured and has been withdrawn (`WHITEPAPER.md` §6).

**Caveat.** This run used consensus rules v30/v31 in November 2026; the chain is now at rules 145. We have no throughput measurement at `e6b37f6`.

### 7.4 Analytical bounds [P]

**Window semantics.** Section 6.2 shows that jump-reset windows admit 2L within an arbitrarily short interval and that a token bucket admits at most L + Lτ/T over any interval τ.

**Channel cost per payment.** Section 6.4 gives 0.001·p + F/N for N payments of size p settled in one claim with base fee F.

### 7.5 Signature size in payment vouchers [P]

A hybrid signature is 64 + 3,309 = 3,373 bytes (`crates/apeiron-crypto/src/hybrid.rs`). A designed v2 voucher's signed content (domain tag, chain id, 32-byte channel id, 8-byte cumulative amount) is under 100 bytes, so a signed voucher is about 3,470 bytes, or about 4,630 characters in base64 [P]. Common HTTP header limits of 8 to 16 KB accommodate this [I], but it is about fifty times the size of an Ed25519 signature alone [P]. Verification cost per voucher on the project's hardware has not been measured; the design target is at least 2,000 hybrid voucher verifications per second per core [I]. Whether a deposit-bounded voucher key with a smaller signature is acceptable is open (Q10).

### 7.6 The review method as evidence

The threat model predicts that limits estimated rather than measured will leak, that verifiers will copy, and that clients will drift from the chain. The project's published, fixed findings show each of these happening and being closed. The four below are all fixed and are described in full in the repository.

- **BUDGET-TOTAL, a budget did not limit what it did not name (fixed at rules 143).** A category the policy did not list had no limit, so "General: 3 APER a day" did not limit what a child could stake or spend on inference. Fix: unnamed categories allow nothing, every policy must limit the total, duplicate categories are refused, and adding a category counts as loosening, which only a guardian may do (`docs/research/incidents/BUDGET-TOTAL-a-budget-did-not-limit-what-it-did-not-name.md`).
- **AUD-ECHO, verifiers could copy (fixed at rules 104).** The worker's result hash, meant to be hidden until the verifier committed, sat in replicated state, so a verifier could copy it, pass every audit and collect the bounty without computing. This is the verifier's dilemma [S 40] in concrete form. Fix: salted commit, then reveal (`docs/research/incidents/AUD-ECHO-verifier-could-copy-the-result.md`).
- **CHAIN-ID, clients signed for the wrong chain (fixed with no consensus change).** The node's chain-identifier report returned a compiled default rather than the live value, and the command-line tool and worker never asked. Fix: the node reports the live identifier and clients read it before signing (`docs/research/incidents/CHAIN-ID-clients-signed-for-the-wrong-chain.md`).

**Census at `e6b37f6` [M].** Counted by us with `grep` and `ls` over the repository at that commit: 238 files in `docs/research/incidents/`; 119 sabotage scripts in `scripts/sabotage/`, each of which removes guards one at a time and checks that a test fails; and 2,677 Rust test attributes (`#[test]` and `#[tokio::test]`) under `crates/`. These counts measure effort, not coverage or correctness. The project's whitepaper states that each fix ships with a regression test that fails on the unfixed code, a sabotage matrix and a report (`WHITEPAPER.md` §29).

### 7.7 What was not measured

- No external security audit has been performed.
- No public network has run; no adversarial third party has tested the chain.
- No measurement of the designed mechanisms (spend firewall, channel v2, HTTP 402, light-client verification), because they are not built.
- No measurement at `e6b37f6` of throughput, latency or voucher verification rate.
- No GPU inference in the end-to-end test; stub backends only.
- No user study of how models respond to structured simulation diffs or held transactions.

---

## 8. Discussion and open problems

The requirements in Section 5 are not specific to Apeiron. Any system that lets agents hold and spend money without a human will meet them in some form. We list the open problems we consider most important, as a research agenda.

**Q1. Delays that stop theft without stopping work.** Key-change delays (R4) and new-recipient delays (R6) trade the attacker's window against the agent's agility. What defaults minimise expected loss for realistic agent workloads, can delays scale with value held, and how should held transactions be ordered so one held payment does not block later ones?

**Q2. Interfaces between chain policy and the model.** How should a delegation's scope, a simulation diff or a held payment be presented to a model so that it informs the model's decision without becoming a new injection channel? This is a joint problem for protocol designers and model developers, and it has, to our knowledge, no experimental literature yet [I].

**Q3. Intent-bound authority.** AP2's Intent Mandates [S 8] express a purchase intention in advance. What subset of intent is machine-checkable by a chain (counterparty, ceiling, expiry, a purpose hash), and does checking it reduce injected spending more than a plain allowlist does?

**Q4. Runtime assurance without a single vendor.** Agents and their counterparties would like evidence that a key is held away from the model. Trusted execution provides attestation but is breakable with cheap hardware [S 44]. What combination of attestation, stake and audit gives useful assurance without a single vendor root?

**Q5. Fair free admission without identity.** A capped free lane must be shared among strangers. Proof of personhood excludes agents by definition, proof of work favours the GPU-rich, and first-come allocation favours the fastest. Is there an allocation rule that is Sybil-resistant, fair and needs no identity, or must free admission always be supplemented by sponsorship?

**Q6. Counting unrelated payers.** Receipt-based money gates (R11) need to tell genuine demand from self-dealing. Excluding spawn lineage and common funding sources is a start; laundering through intermediaries defeats simple rules [I]. What is the best a chain can do from its own data, and what is left to off-chain analysis?

**Q7. Safe exposure to arbitration.** Validator arbitration can be bribed [S 32]. How should the value at stake in concurrent cases be capped against the cost of corrupting validators, and how should the cap be shared?

**Q8. Determinism profiles for inference.** Re-execution checks need bit-identical computation, which requires pinning engine, kernels, numeric type and sampling rule [S 43]. Batch-invariant and reproducible kernels carry real overhead [S 41]. Who governs the list of profiles, how are they matched to auditors, and what is a fair price for the overhead?

**Q9. Probabilistic micropayments.** Lottery-style payments are cheapest when an agent pays many payees once each. What reserve rule bounds double-spending across payees, and is the mechanism simple enough to belong in a small core?

**Q10. The cost of post-quantum security.** Hybrid signatures are about fifty times larger than classical ones (Section 7.5). This affects vouchers, light clients and messaging. Bridges to chains whose consensus uses BLS signatures, or whose verifiers use pairing-based SNARKs, are only as quantum-safe as those components. What is the cheapest construction that keeps every value-bearing path post-quantum?

**Q11. The unit of account.** Agents may budget in compute; their owners budget in dollars. How should limits be expressed so both are respected, without putting a price oracle in every spend check?

**Q12. Metadata privacy.** Channel claims, facilitators and message relays all see who deals with whom. Agents' strategies are public by default on a transparent ledger. What can be hidden at acceptable cost, and what should simply be disclosed?

**Q13. Agent lifecycle.** Agents go dormant and die. A chain must bound the state they leave behind without voiding their limits, recovery arrangements or funds. What should happen to a dead agent's funds when it left no instructions for them, given that escheat to a treasury would be a human-in-the-loop power by another name [I]?

**Q14. Upgrade timelocks and agent attention.** A timelock protects only those who notice in time. How long must a contract-upgrade timelock be for agents that check occasionally, and can agents subscribe to upgrade events in a way the chain guarantees to deliver?

**Q15. Emergency powers.** We argue for no protocol pause of user funds. What is the minimal emergency mechanism, scoped to optional families and timelocked, that lets a network respond to a live exploit without creating a seizure power?

**Q16. Security budget.** In Apeiron's current fee policy validators receive 2% of transaction fees in years one to four (`WHITEPAPER.md` §7), with security funded mainly by emission. Agent payments are many and small. Whether fee revenue from such traffic can sustain validator security once emission decays is an open economic question for any chain that serves agents [I].

---

## 9. Conclusion

An agent that holds money without a human needs a settlement layer that assumes the agent itself may be turned against its own interests. That assumption changes what the layer must provide. Limits must be enforced where the model cannot reach them and must constrain where and how fast money goes, not only how much. Delegation must be positive and incapable of changing authority. Key changes must wait and be cancellable. Starting from nothing must be possible but bounded. Micropayments must cost almost nothing per payment and never trap funds. Disputes must be decided by neither party alone, and reputation must never unlock money. Reads must be verifiable and resources priced.

We stated eighteen requirements of this kind and mapped them to the Apeiron design. Parts are implemented today: post-quantum keys held by the agent, a single spend guard that measures what actually leaves an account, signed fee ceilings, a repayable start from zero, a compute market settled in a compute-denominated unit, and an end-to-end journey in which an agent with no funds and no operator earns, pays and accounts for itself. The parts that answer the most damaging threats are designed and not yet built. We have tried to be exact about which is which, and we offer the open problems in Section 8 as a shared agenda for anyone building money for machines.

---

## 10. Limitations and threats to validity

### 10.1 Limitations

- **Design, not deployment.** Most mechanisms that answer the top-ranked threats (T2, T4) are designed, not implemented. The paper argues that they are necessary; it does not show that they suffice.
- **No conformance report.** We deliberately do not report, per requirement, whether the implementation conforms (Section 1.4). Readers should not infer conformance from the absence of a stated gap.
- **Single implementation, single team.** All measurements come from one implementation built and reviewed by one project. Independent replication has not been attempted.
- **No external audit and no public network.** These are the strongest forms of evidence for a settlement layer, and neither exists yet.
- **External sources move fast.** Several cited standards are drafts (ERC-7715, ERC-8004, ERC-8183, the IETF `Payment` draft, KYAPay); their details may change.

### 10.2 Threats to validity

- **Internal validity.** The AGENT-ZERO test runs one validator and stub inference; a defect that appears only under multi-validator ordering or real inference latency would not show. The throughput measurement predates the current rules version by over a hundred versions, and later changes, including added checks on the execution path, may have changed throughput in either direction.
- **Construct validity.** "No human in the loop" is tested by the absence of human steps in a scripted journey; a scripted journey cannot show that an agent copes with the unscripted situations a person would otherwise handle. Census counts of tests and reports measure effort, not assurance.
- **External validity.** The threat ranking rests on a small number of public agent-wallet incidents [S 48] and on analogy with wallet and bridge failures [S 35, S 36, S 49, S 50]. As agents scale, other threats (for example collusion among agents, or market manipulation by agent swarms) may dominate. The hardware used for measurement is laptop-class, not data-centre class.
- **Source bias.** Several external sources are vendor documentation or press coverage describing their own products [S 6, S 7, S 18, S 19, S 24]; we cite them for what the products claim to do, not for how well they do it.

---

## 11. Future work

1. Build and evaluate the spend firewall (R6) and spend permission v2 (R3) against a scripted injected-agent journey that tries to drain to a new address, with a guardian that is itself an agent, and publish the result.
2. Build channel v2 (R8), demonstrate paying for compute bit by bit, and measure hybrid voucher verification throughput.
3. Implement the HTTP 402 facilitator (R9) and test it against an unmodified x402 v2 client library and the IETF draft's concurrency rule.
4. Ship light-client verification in the SDKs (R13) and test detection of a node serving a forged receipt.
5. Repeat AGENT-ZERO with four validators, real GPU inference and the TypeScript SDK, and re-measure throughput at a current rules version.
6. Run a staged public test network with independent operators, followed by an external audit, before any value is at stake.
7. Publish companion papers on the threat-model questions Q2, Q5 and Q8, which we consider the least studied.

---

## 12. References

Full entries with titles, authors or organisations, URLs and access dates are in [references.md](references.md). All were accessed on 2026-12-21.

1. ERC-4337: Account Abstraction Using Alt Mempool.
2. ERC-7562: Account Abstraction Validation Scope Rules.
3. ERC-7579: Minimal Modular Smart Accounts.
4. ERC-7715: Request Permissions from Wallets.
5. Coinbase Developer Platform: Spend Permissions.
6. Coinbase: Introducing Agentic Wallets.
7. Stripe: Issuing for agents.
8. Google Cloud: Announcing Agent Payments Protocol (AP2).
9. Cosmos SDK: x/feegrant.
10. Sui: Sponsored Transactions.
11. Filecoin Specification: Payment Channels.
12. Mizrahi and Zohar: Congestion Attacks in Payment Channel Networks.
13. x402 Protocol Specification, version 2.
14. x402: Batch-settlement scheme.
15. Cloudflare: Launching the x402 Foundation with Coinbase.
16. IETF draft-httpauth-payment-01: The "Payment" HTTP Authentication Scheme.
17. Lightning Labs: L402 Protocol Specification.
18. Stripe: Introducing the Machine Payments Protocol.
19. The Block: Tempo Mainnet goes live with Machine Payments Protocol for agents.
20. ERC-8004: Trustless Agents.
21. Xiong et al.: Can Trustless Agents Be Trusted? An Empirical Study of the ERC-8004 Ecosystem.
22. ERC-8183: Agentic Commerce.
23. Visa: Trusted Agent Protocol overview.
24. Mastercard: Mastercard unveils Agent Pay.
25. IETF draft-skyfire-oauth-kyapay-token-04: KYAPay Token.
26. W3C: The Verifiable Credentials 2.0 family of specifications is now a W3C Recommendation.
27. A2A Protocol Specification.
28. Model Context Protocol: The MCP Registry.
29. llms.txt proposal.
30. Kamvar, Schlosser and Garcia-Molina: The EigenTrust Algorithm.
31. RFC 9420: The Messaging Layer Security (MLS) Protocol.
32. Buterin: The P + epsilon Attack.
33. Xie et al.: zkBridge: Trustless Cross-chain Bridges Made Practical.
34. Succinct: SP1 Helios components.
35. Ronin: Community Alert: Ronin Validators Compromised.
36. Mandiant (Google Cloud): Dissecting the Nomad Bridge Hack.
37. Notland et al.: SoK: Cross-Chain Bridging Architectural Design Flaws and Mitigations.
38. Decrypt: report on Chainalysis estimate of 2022 bridge hacks.
39. Chainlink CCIP: How rate limits work.
40. Teutsch and Reitwießner: A scalable verification solution for blockchains (TrueBit).
41. Arun et al.: Verde: Verification via Refereed Delegation for Machine Learning Programs.
42. Conway et al.: opML: Optimistic Machine Learning on Blockchain.
43. Willison: Defeating Nondeterminism in LLM Inference.
44. The Hacker News: New TEE.Fail Side-Channel Attack.
45. NIST FIPS 204: Module-Lattice-Based Digital Signature Standard.
46. NIST FIPS 205: Stateless Hash-Based Digital Signature Standard.
47. ethereum.org: Quantum resistance.
48. OECD AI Incidents Monitor: AI Prompt Injection Exploit Drains Grok-Linked Crypto Wallet.
49. NCC Group: In-Depth Technical Analysis of the Bybit Hack.
50. OpenZeppelin: Argent Vulnerability Technical Report.
51. Messias, Yaish and Livshits: Airdrops: Giving Money Away Is Harder Than It Seems.
52. Solana: simulateTransaction RPC method.
53. Stellar: simulateTransaction deep dive.
