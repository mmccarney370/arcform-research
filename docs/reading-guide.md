# Reading guide

Start where your work is closest. Each path takes under an hour.

## If you build AI agents, agent frameworks or tools that let models pay

Your question is probably: *what can go wrong when my agent holds money, and what
should the infrastructure underneath it guarantee?*

1. [AR-1 §4, the threat model](../papers/AR-1-agent-native-settlement/paper.md): fifteen threats, starting from the case where the agent itself is the attacker after its inputs are poisoned.
2. [AR-1 §5, requirements R3 to R6](../papers/AR-1-agent-native-settlement/paper.md): delegated authority, key changes, spend limits enforced at consensus, and limits on destination and timing.
3. [CS-09](../case-studies/CS-09-spend-caps-that-forgot-and-retries-that-paid-twice.md): an agent payment tool whose spend caps forgot after a restart and whose retries could pay twice. Directly relevant to any MCP or function-calling payment tool.
4. [CS-02](../case-studies/CS-02-spawning-a-child-took-a-strangers-account.md) and [CS-05](../case-studies/CS-05-a-budget-did-not-limit-what-it-did-not-name.md): parent and child agents, and budgets that did not cover what they did not name.
5. [RESEARCH_AGENDA.md, Track A](../RESEARCH_AGENDA.md#track-a-agent-settlement-and-security): Q2, how chain policy should be shown to a model without becoming an injection channel.

## If you adopt AI coding agents for security-critical code

Your question is probably: *how do I know code written this way is correct, and
stays correct?*

1. [The review protocol](../methodology/review-protocol.md): how each AI-written step is checked against its brief before it merges.
2. [AR-2](../papers/AR-2-breakage-testing/paper.md), especially Proposition 2 (masking) and the table of first-run survivors: why passing regression tests are weak evidence.
3. [`tools/breakage-matrix`](../tools/breakage-matrix/README.md): run the worked example in two minutes.
4. [AR-4 §5.4](../papers/AR-4-incident-taxonomy/paper.md): how 179 defects were actually found, by reading code, tests or running the system.
5. [RN-1](../notes/RN-1-executable-review-findings-and-matrix-decay.md): reviewers who write failing tests, how sabotage matrices decay as code changes, and a guard that could never fail. Then [RN-2](../notes/RN-2-reviewer-tests-across-rounds-and-metered-determinism.md): keeping reviewer tests as a ledger across rounds, and a cheap concurrency test for metered execution.

## If you research blockchains, payments or mechanism design

1. [AR-1 §2](../papers/AR-1-agent-native-settlement/paper.md): related work and a comparison table on agent-relevant axes.
2. [RP-1](../papers/RP-1-compute-denominated-money/README.md): the reserve classification and the depth condition λR > P for compute-denominated money.
3. [AR-4](../papers/AR-4-incident-taxonomy/paper.md) and the [dataset](../data/incidents/README.md): a coded record of defects in a pre-production chain.
4. [RESEARCH_AGENDA.md](../RESEARCH_AGENDA.md): sixteen open questions.

## If you work on post-quantum migration

1. [AR-3](../papers/AR-3-post-quantum-agent-keys/note.md): strict hybrid Ed25519 + ML-DSA-65 signatures, seed-derived keys, multi-implementation checks, and measured costs.
2. [RESEARCH_AGENDA.md, Q10](../RESEARCH_AGENDA.md#track-c-cryptography-for-long-lived-agents).

## Terms

The [glossary](glossary.md) defines about 100 terms used across the repository.
