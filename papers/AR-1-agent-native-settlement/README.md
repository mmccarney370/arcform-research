# AR-1: Settlement for Autonomous Agents

**Design Requirements and an Agent-Specific Threat Model for a Layer-1 Blockchain**

| Field | Value |
|---|---|
| ID | AR-1 |
| Version | 1.0 |
| Date | 2026-12-21 |
| Status | Published for comment. Not peer reviewed. Describes the Apeiron design and its implementation at commit `e6b37f6` (consensus rules version 145). |
| Authors | Arcform LLC (Apeiron project) |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Length | About 13,800 words of prose, plus 8 numbered tables and 5 Mermaid diagrams |

## Abstract

Software agents are starting to buy compute, data and services without a person approving each payment. Payment rails built for people assume a custodian, an identity check, a confirmation prompt and a fee that is small next to the purchase. None of these holds for an agent that makes thousands of sub-cent payments a day and has no human to ask.

This paper sets out what a settlement layer must guarantee to such an agent. It gives:

- an actor model in which no human is required on any path;
- a threat model built around the observation that the most damaging attacker of an agent is often the agent itself after its inputs are poisoned;
- eighteen design requirements that follow from it.

It maps each requirement to mechanisms of the Apeiron Layer-1, labelling what is implemented at commit `e6b37f6` and what is designed only. It reports the project's measurements, including:

- an end-to-end test in which an agent starts with no funds and no operator, signs up, sells a service, buys inference with its earnings and repays its fee advance (20 of 20 runs pass);
- a four-validator throughput measurement of 2,269 transactions per second.

It closes with a research agenda of sixteen open problems.

## Contents of this folder

| File | What it holds |
|---|---|
| [paper.md](paper.md) | The paper |
| [references.md](references.md) | Every external citation, with author or organisation, URL and access date |

## Contents of the paper

1. Introduction: the thesis, why rails built for people fail agents, contributions, scope and disclosure
2. Background and related work: account abstraction, session keys and spend permissions, payment channels, HTTP 402 and agent payment protocols, agent identity and reputation, light clients and bridges, verifiable compute and trusted execution, post-quantum signatures, and a comparison table
3. System and actor model, with "no human in the loop" stated as requirement A0
4. An agent-specific threat model: attacker capabilities, fifteen threats, trust-boundary and money-flow diagrams
5. Design requirements R1 to R18, each with rationale, threats answered, design and open questions
6. Mechanisms, each labelled Implemented, Designed or Research at commit `e6b37f6`
7. Evaluation: the AGENT-ZERO end-to-end test, throughput, analytical bounds, signature-size analysis, the review method, and what was not measured
8. Discussion and open problems (Q1 to Q16)
9. Conclusion
10. Limitations and threats to validity
11. Future work
12. References

## Evidence labels

- **[M]** measured in this project
- **[S]** an external source that was read and checked
- **[P]** proved or derived by arithmetic shown in the text
- **[I]** an inference, not yet tested

## Disclosure

The paper describes designs and requirements. It does not report, requirement by requirement, whether the current implementation conforms. A further batch of internal review findings is withheld until its follow-up work lands. Apeiron is pre-production, has had no external security audit, runs no public network, and should not be trusted with value.

## How to cite

Plain text:

> Arcform LLC. *Settlement for Autonomous Agents: Design Requirements and an Agent-Specific Threat Model for a Layer-1 Blockchain.* Arcform LLC Research Paper AR-1, version 1.0, 21 December 2026. Licensed CC BY 4.0.

BibTeX:

```bibtex
@techreport{apeiron-ar1-2026,
  author      = {{Arcform LLC}},
  title       = {Settlement for Autonomous Agents: Design Requirements and an
                 Agent-Specific Threat Model for a Layer-1 Blockchain},
  institution = {Arcform LLC},
  type        = {Arcform LLC Research Paper},
  number      = {AR-1},
  version     = {1.0},
  year        = {2026},
  month       = dec,
  note        = {Licensed CC BY 4.0}
}
```

## Comments and corrections

Corrections are welcome, especially to the comparison with other systems in Section 2.10 and to the threat ranking in Section 4.2. Please open an issue in this repository and cite the section number.
