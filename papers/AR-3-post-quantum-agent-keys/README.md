# AR-3: Post-Quantum Keys for Long-Lived Autonomous Agents

*Hybrid signatures, crypto-agility and migration on a Layer-1 chain*

| Field | Value |
|---|---|
| ID | AR-3 |
| Type | Design note |
| Authors | Arcform LLC (Apeiron project) |
| Version | 1.0 |
| Date | 2026-12-21 |
| Status | Draft. Not peer reviewed. The code it describes has not been externally audited. |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Code described | Apeiron repository, commit `e6b37f6` (consensus rules version 145) |
| Read | [`note.md`](note.md) · [`references.md`](references.md) |

## Summary

Autonomous agents keep their keys for years and have no human standing by to
rotate them, while every public key they reveal stays on the ledger. The note
asks what a chain must do so that such keys stay sound when the cryptography
under them may not, and answers with the Apeiron network's design:

- every transaction and consensus vote is signed with **Ed25519 and ML-DSA-65
  (FIPS 204)**, and **both must verify**; the algorithm comes from the
  registered key, never from the submitted signature;
- both halves derive from **one 32-byte seed** under separate domains, with
  fail-closed entropy checks and a self-test;
- keys at rest are **sealed** with AES-256-GCM under HKDF-SHA3 keys, unlocked
  by a key file (for unattended agents) or an Argon2id passphrase;
- **single-implementation risk** is handled by a backend replacement after a
  verifier advisory, regression vectors across upgrades, a three-way
  differential test (471,045 inputs, 0 disagreements) and an off-consensus
  watchdog;
- **migration** keeps an agent's address fixed while its algorithm changes; the
  algorithm tag and permanent addresses exist today, while the on-chain
  registry, a level-5 tier and a hash-based recovery key are planned.

## Key numbers

| Figure | Value | Evidence |
|---|---|---|
| Hybrid signature | 3,373 bytes (64 + 3,309) | FIPS 204 sizes [S] |
| Hybrid public key | 1,984 bytes (32 + 1,952) | FIPS 204 sizes [S] |
| Plain transfer as gossiped | 5,577 bytes, about 96% of it key and signature | measured [M]; share [I] |
| Hybrid verification, valid signature (p50) | 126 µs, about 91% of a transfer's 138 µs | measured on one development machine [M] |
| Differential test of three ML-DSA implementations | 471,045 inputs, 0 disagreements | measured [M] |
| Sustained throughput, four validators on two hosts | 2,269 transactions per second | measured [M] |

## Contributions

1. A threat model and seven requirements for long-lived autonomous signers.
2. A code-referenced description of strict hybrid verification, seed-derived
   keys and sealed keystores.
3. A treatment of single-implementation risk for post-quantum signatures in
   consensus, including why a second implementation must stay off the
   consensus path until its verdict is itself a consensus rule.
4. A migration design that changes an agent's algorithm without changing its
   identity, with implemented and planned parts kept apart.
5. Measured costs and projections for a level-5 parameter set.
6. A comparison with NIST IR 8547, RFC 9794, RFC 9955, RFC 10073 and the
   published plans of Ethereum, Sui, Algorand, QRL and Bitcoin.

## Diagrams in the note

- Key hierarchy, from operating-system entropy to address and keystore (§4.1).
- The order of checks in strict hybrid verification (§4.3).
- The ML-DSA watchdog beside mempool admission (§5.2).
- The planned algorithm lifecycle and an agent's migration sequence (§6.2,
  §6.3).

The diagrams are written in Mermaid and render on GitHub.

## Evidence labels

[M] measured in this project · [S] external source, read and verified on
2026-12-21 · [P] proved · [I] inference by the authors.

## How to cite

> Arcform LLC. *Post-Quantum Keys for Long-Lived Autonomous Agents: Hybrid
> Signatures, Crypto-Agility and Migration on a Layer-1 Chain.* Design note
> AR-3, version 1.0, 21 December 2026. Draft, not peer reviewed.

Terms used here are defined in the repository glossary,
[`../../docs/glossary.md`](../../docs/glossary.md).
