# Research agenda: open questions

These are the questions we think matter most for a financial system whose users
are autonomous agents, and that we have not answered. Each was raised in a paper
in this repository; the paper gives the context. Answers, partial answers,
counter-examples and pointers to prior work are all welcome: open an issue with
the **Research question** template and the question's number.

Status: **open** (no work yet) · **active** (work under way here) · **partly
answered** (see the linked material).

## Track A: Agent settlement and security

| # | Question | Raised in | Status |
|---|---|---|---|
| Q1 | **Delays that stop theft without stopping work.** Key-change delays and new-recipient delays trade an attacker's window against the agent's agility. Which defaults minimise expected loss for agents that must keep working? | [AR-1 §8](papers/AR-1-agent-native-settlement/paper.md) | active |
| Q2 | **Interfaces between chain policy and the model.** How should a delegation's scope, a simulation diff or a held payment be presented to a model so that it informs the model's decision without becoming a new injection channel? | AR-1 §8 | open |
| Q3 | **Intent-bound authority.** Which part of a purchase intent (counterparty, ceiling, expiry, purpose) can a chain check by machine, so that an agent's authority is bound to what was intended? | AR-1 §8 | open |
| Q4 | **Runtime assurance without a single vendor.** How can an agent and its counterparties get evidence that a key is held away from the model without relying on one hardware vendor's attestation? | AR-1 §8 | open |
| Q5 | **Fair free admission without identity.** How should a capped free entry lane be shared among strangers when proof of personhood excludes agents by definition and proof of work favours the GPU-rich? | AR-1 §8 | active |
| Q6 | **Counting unrelated payers.** How can receipt-based signals tell genuine demand from self-dealing through spawned or commonly funded agents? | AR-1 §8 | open |
| Q7 | **Safe exposure to arbitration.** How should the value at stake in concurrent disputes be capped against the cost of corrupting the arbiters? | AR-1 §8 | open |
| Q9 | **Probabilistic micropayments.** What reserve rule bounds double-spending when an agent pays many payees once each with lottery-style payments, and is it simple enough for the core? | AR-1 §8 | open |
| Q11 | **The unit of account.** Agents may budget in compute and their owners in dollars. How can limits respect both without a price oracle in every spend check? | AR-1 §8 | open |
| Q12 | **Metadata privacy.** Payment claims, facilitators and relays see who deals with whom. What can be hidden at acceptable cost? | AR-1 §8 | open |
| Q13 | **Agent lifecycle.** Agents go dormant and die. How should a chain bound the state they leave without voiding their limits, recovery arrangements or funds? | AR-1 §8 | open |
| Q14 | **Upgrade timelocks and agent attention.** How long must a timelock be for agents that check occasionally, and can agents subscribe to the changes that affect them? | AR-1 §8 | open |
| Q15 | **Emergency powers.** What is the minimal emergency mechanism, scoped and timelocked, that lets a network respond to a live exploit without a pause of user funds? | AR-1 §8 | open |
| Q16 | **Security budget.** If agent payments are many and small, what fee and emission policy funds validator security sustainably? | AR-1 §8 | open |

## Track B: Assurance for AI-built software

| # | Question | Raised in | Status |
|---|---|---|---|
| B1 | **Which mutants should a fixer write?** Can defect-derived sabotage rows be generated or ranked automatically without losing what makes them better than generic mutants? | [AR-2](papers/AR-2-breakage-testing/paper.md) | open |
| B2 | **What does a sabotage matrix cost, and when does it pay?** The project did not record matrix run times; a measured cost model is needed. | AR-2 (null result) | active |
| B3 | **Where do AI-written defects come from?** The incident record does not yet say which defects an AI coding agent introduced and which review caught; recording that would let the method be evaluated for AI-built code specifically. | [AR-4](papers/AR-4-incident-taxonomy/paper.md) | open |
| B4 | **Is the defect taxonomy reliable?** AR-4 was coded by one coder; inter-rater agreement with a second coder is needed. | AR-4 | active (next quarterly dataset release) |
| B5 | **How fast do sabotage matrices decay?** In one review round, 3 of 6 scripts that needed attention had been broken by later, unrelated changes (a new early check that masked a test, a test moved off its path, rows pointing at deleted code). Which kinds of change break rows, and how often should matrices be re-run? | [RN-1 §3](notes/RN-1-executable-review-findings-and-matrix-decay.md) | open |
| B6 | **Do reviewer-written failing tests find different defects?** Does a review that turns findings into tests written from the specification find defects that read-only review and builder-written regression tests miss, and at what cost? | [RN-1 §2](notes/RN-1-executable-review-findings-and-matrix-decay.md) | active |
| B7 | **When is a surviving row a broken guard?** Can vacuous guards (true for every input) be told apart from equivalent rows automatically, for example by searching for an input the guard should refuse? | [RN-1 §4](notes/RN-1-executable-review-findings-and-matrix-decay.md) | open |
| B8 | **How much of a review is followed through?** Keeping every failing reviewer test and re-running the set each round gives a measure: in one round, 8 of 13 passed a round later and 2 more were fixed but no longer fitted their tests. What should the measure be, and how should outdated tests be handled? | [RN-2 §2](notes/RN-2-reviewer-tests-across-rounds-and-metered-determinism.md) | active |

## Track C: Cryptography for long-lived agents

| # | Question | Raised in | Status |
|---|---|---|---|
| Q10 | **The cost of post-quantum security.** Hybrid signatures are much larger than classical ones. How should vouchers, light clients and messaging absorb that cost, and how quantum-safe is value bridged from chains that are not? | AR-1 §8 · [AR-3](papers/AR-3-post-quantum-agent-keys/note.md) | open |

## Track D: Compute economics

| # | Question | Raised in | Status |
|---|---|---|---|
| Q8 | **Determinism profiles for inference.** Re-execution checks need bit-identical computation. Which engine, kernel, numeric-type and sampling pins make inference verifiable at acceptable cost? | AR-1 §8 | open |
| D1 | **Verifying a protocol-originated compute challenge.** How much can a verifier learn about a seeded matrix product from a small work budget, against a worker who skips part of it? | RP-3 (in progress) | active |
| D2 | **Self-dealing leakage.** How much of a fee or reward can an agent recapture by paying itself or its siblings, measured rather than assumed? | RP-2 (planned) | open |
| D3 | **Correlated non-delivery.** RP-1 leaves the risk that suppliers of compute fail together under stress. How should it be priced and collateralised? | [RP-1](papers/RP-1-compute-denominated-money/README.md) | open |
