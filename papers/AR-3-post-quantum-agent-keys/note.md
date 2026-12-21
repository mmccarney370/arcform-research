# Post-Quantum Keys for Long-Lived Autonomous Agents: Hybrid Signatures, Crypto-Agility and Migration on a Layer-1 Chain

| Field | Value |
|---|---|
| ID | AR-3 |
| Title | Post-Quantum Keys for Long-Lived Autonomous Agents: Hybrid Signatures, Crypto-Agility and Migration on a Layer-1 Chain |
| Type | Design note |
| Authors | Arcform LLC (Apeiron project) |
| Version | 1.0 |
| Date | 2026-12-21 |
| Status | Draft. Not peer reviewed. The cryptographic code it describes has not been externally audited. |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Code described | Apeiron repository, commit `e6b37f6` (2026-12-20), consensus rules version 145 |
| Abstract | Software agents that hold money on a public chain keep their keys for years and have no human standing by to rotate them. Every public key they reveal stays on the ledger, so a signature scheme that falls later, to a quantum computer or to new mathematics, endangers whatever those keys still control. This note describes how the Apeiron Layer-1 chain signs every transaction and consensus vote with a hybrid of Ed25519 and ML-DSA-65 (FIPS 204), verified strictly so that neither half can be omitted; how both halves are derived from one 32-byte seed and stored in sealed keystores; how the chain checks the one ML-DSA implementation that decides consensus against two independent ones; and what the hybrid costs in bytes and verification time, from measured figures, with projections marked as such. It compares the design with NIST and IETF guidance and with the published plans of other chains, separates what is implemented from what is planned, and sets out a migration design for moving accounts between algorithms without changing their addresses. |

**Evidence labels.** [M] measured in this project; [S] external source, read and
verified on 2026-12-21; [P] proved; [I] inference by the authors. Code
references are to the Apeiron repository at commit `e6b37f6`; the note is
written to be read without access to it.

---

## Contents

1. [Introduction and contributions](#1-introduction-and-contributions)
2. [Why agents change the threat model](#2-why-agents-change-the-threat-model)
3. [Standards and guidance](#3-standards-and-guidance)
4. [The design as implemented](#4-the-design-as-implemented)
5. [Single-implementation risk](#5-single-implementation-risk)
6. [Crypto-agility and migration](#6-crypto-agility-and-migration)
7. [Cost: bytes and verification time](#7-cost-bytes-and-verification-time)
8. [Comparison with other chains and with guidance](#8-comparison-with-other-chains-and-with-guidance)
9. [Discussion](#9-discussion)
10. [Limitations](#10-limitations)
11. [Threats to validity](#11-threats-to-validity)
12. [Future work](#12-future-work)
13. [References](#13-references)

---

## 1. Introduction and contributions

A blockchain account is a public key and the value bound to it. For a person,
the key is managed by someone who can notice a warning, read an advisory and
move funds. An autonomous agent has no such custodian. It may run unattended
for months, hold balances, stake, escrow payments for work in progress and sign
agreements that others rely on long after they were made. The question this
note addresses is what a chain must do so that such an agent's keys stay sound
for as long as the agent lives, when the cryptography under them may not.

The Apeiron network is a pre-production Layer-1 chain built for autonomous AI
agents. Since its first block it has required two signatures on every
transaction and every consensus message: one classical (Ed25519) and one
post-quantum (ML-DSA-65, standardised by NIST as FIPS 204). This note
describes that design as it stands in the code, the engineering work that
hardened it, what it costs, and the migration design that is planned but not
built.

**Contributions.**

1. A threat model for long-lived autonomous signers (§2), which explains why
   the post-quantum question arrives earlier for agents than for people, and
   states requirements independent of any one chain.
2. A description, with code references, of a hybrid Ed25519 + ML-DSA-65
   signature scheme on a production-path codebase: strict verification in
   which both halves are mandatory, deterministic derivation of both halves
   from one seed with fail-closed entropy checks, and sealed keystores (§4).
3. A treatment of single-implementation risk for post-quantum signatures in
   consensus: a backend replacement after a verifier advisory, regression
   vectors across library upgrades, a three-way differential test with 471,045
   inputs and no disagreement, and an off-consensus watchdog, with the reason
   it must stay off the consensus path (§5).
4. A migration design that keeps an agent's address fixed while its algorithm
   changes, laid out against the state of the code, with what exists and what
   is planned kept apart (§6).
5. Measured costs: the hybrid signature check is about 126 µs of a 138 µs
   transfer, and the key and signature are about 96% of a transfer's 5,577
   bytes. From these the note projects the cost of a stronger parameter set
   (§7).
6. A comparison with NIST IR 8547, the IETF hybrid-signature documents, and the
   published post-quantum plans of Ethereum, Sui, Algorand, QRL and Bitcoin
   (§8).

---

## 2. Why agents change the threat model

### 2.1 Four ways a signature fails

A signature scheme fails in practice in one of four ways [I]:

| Threat class | What happens | Example (verified sources) |
|---|---|---|
| Quantum cryptanalysis | A large fault-tolerant quantum computer runs Shor's algorithm against the discrete-logarithm or factoring problem | Resource estimates for 256-bit elliptic-curve discrete logarithms on secp256k1 of at most 1,200 logical qubits and 90 million Toffoli gates, or 1,450 logical qubits and 70 million Toffoli gates, running "in minutes using fewer than half a million physical qubits" under stated hardware assumptions [S: Babbush et al., ePrint 2026/625]. RSA-2048 in under a week with fewer than a million noisy qubits [S: Gidney 2025] |
| Classical cryptanalysis | New mathematics weakens a scheme without any quantum computer | A 2026 quantum algorithm against structured lattices, which the Cryptography Incident Review Group (CIRG) judged to "fall far short of compromising the current NIST standards" while recommending the highest available security level, hybrids across mathematical families and agile designs [S: CIRG 2026] |
| Implementation faults | A correct scheme is implemented or executed wrongly | A single fault-injected signature from hedged Dilithium recovered the secret key with probability 0.582 in a single trace on an ARM Cortex-M4 [S: Jendral 2024]. A verifier advisory in the ML-DSA library this project once used is described in §5 [M] |
| Key theft | The algorithm holds but the key leaves its owner | Not cryptanalysis at all; addressed in this note only where storage of keys is concerned (§4.5) |

Elliptic-curve signatures, Ed25519 among them, fall to the first class. The
estimate above is for secp256k1; Ed25519 uses a curve of comparable size, so we
expect a comparable cost, but the cited work does not estimate it [I].

### 2.2 What is different about an agent

Four properties of an autonomous agent move the post-quantum question earlier
[I]:

- **Keys live for years.** An agent's identity is its key. Reputation,
  stake, delivery history, open escrows and the agreements other agents have
  accepted from it all attach to that identity. Rotating it is not free, so
  the pressure is to keep it.
- **No human stands by.** A person can read an advisory and move funds. An
  agent does only what its code anticipated. A chain that expects users to
  react to a cryptographic break has no answer for users that cannot react.
- **Public keys are permanent records.** On a ledger every public key that
  has signed once stays readable forever. For encryption the familiar risk is
  "harvest now, decrypt later". For signatures the analogous risk, which we
  call *harvest now, forge later*, is that a key recorded today can be forged
  on the day a quantum computer exists, against whatever that key still
  controls on that day [I]. The longer keys live, the more they control when
  that day comes.
- **Long-lived state.** Agents sign things that stay valid for a long time:
  standing authorisations, budgets and delegations. A later
  forgery against such state does not need to win a race against a fresh
  transaction.

### 2.3 Requirements

From the above we take the following requirements for a chain that hosts
long-lived autonomous signers. They are stated independently of Apeiron, and
§8 measures Apeiron against them.

| ID | Requirement |
|---|---|
| R1 | No single scheme break should let an attacker sign for an account. |
| R2 | A verifier must never let the signer choose which algorithms are checked. |
| R3 | One secret must be enough to back up and restore every key an agent holds, and key generation must refuse a visibly broken random source. |
| R4 | Keys at rest must be unreadable without a secret held elsewhere, with a format that does not depend on public-key cryptography. |
| R5 | No single implementation of a post-quantum algorithm should be able to change consensus silently. |
| R6 | An account must be able to change algorithm without changing its identity, through a defined on-chain procedure rather than a hard fork. |
| R7 | The cost of each algorithm in bytes and time must be measured, priced and published. |

---

## 3. Standards and guidance

**NIST standards.** On 13 August 2024 NIST published three post-quantum
standards: FIPS 203 (ML-KEM, a key-encapsulation mechanism), FIPS 204 (ML-DSA,
a module-lattice signature scheme) and FIPS 205 (SLH-DSA, a stateless
hash-based signature scheme derived from SPHINCS+) [S: NIST FIPS 203, 204,
205]. NIST's standards page states that a further FIPS for a signature
derived from FALCON is in development [S: NIST PQC standards page].

FIPS 204 defines three parameter sets [S: FIPS 204, Tables 1 and 2]:

| Parameter set | NIST category | Public key (bytes) | Private key (bytes) | Signature (bytes) |
|---|---|---|---|---|
| ML-DSA-44 | 2 | 1,312 | 2,560 | 2,420 |
| ML-DSA-65 | 3 | 1,952 | 4,032 | 3,309 |
| ML-DSA-87 | 5 | 2,592 | 4,896 | 4,627 |

ML-DSA is designed to be strongly existentially unforgeable under chosen
message attack (SUF-CMA). Its default signing mode is *hedged*, mixing fresh
randomness with precomputed randomness, and the standard advises that the
deterministic variant "should not be used on platforms where side-channel
attacks are a concern". Signing and verification take a context string of at
most 255 bytes, empty by default [S: FIPS 204, §3.1, §5.2].

For SLH-DSA, FIPS 205 lists, among others, SLH-DSA-SHAKE-128s (category 1,
32-byte public key, 7,856-byte signature) and SLH-DSA-SHAKE-256s (category 5,
64-byte public key, 29,792-byte signature) [S: FIPS 205, Table 2].

NIST's security categories are defined by reference to symmetric primitives:
category 1 matches key search on a 128-bit block cipher, category 3 a 192-bit
block cipher, and category 5 a 256-bit block cipher [S: NIST IR 8547,
Table 1].

**NIST IR 8547** (*Transition to Post-Quantum Cryptography Standards*, October
2026) lists ECDSA, EdDSA and RSA signatures as deprecated after 2030 and
disallowed after 2035. It accepts dual signatures, "two (or more) signatures on
a common message", provided all component signatures verify and "at least one
component digital signature algorithm is NIST-approved" [S: NIST IR 8547,
§3.2.2, Table 2].

**IETF.** RFC 9794 (June 2025) fixes terminology: a *PQ/T hybrid digital
signature* has at least one post-quantum and at least one traditional
component [S: RFC 9794]. RFC 9955, *Hybrid Signature Spectrums* (July 2026),
defines degrees of *non-separability*: under weak non-separability (WNS) a
component cannot be removed without leaving evidence somewhere in the system;
under strong non-separability (SNS) a component extracted from a hybrid
signature fails verification on its own; simultaneous verification (SV)
requires that a verifier cannot stop after one component [S: RFC 9955].
RFC 10073 (November 2026) standardises composite ML-DSA for X.509. It pairs
Ed25519 with ML-DSA-44 and ML-DSA-65, among other combinations, reports a
signature as valid "if and only if all component signatures were successfully
validated", and states that it provides WNS for both components and a limited
form of SNS for the ML-DSA component [S: RFC 10073].

**Review of the 2026 lattice result.** CIRG's assessment (30 November 2026)
recommends continuing the move to post-quantum cryptography, choosing the
highest security level an application supports, combining schemes from
different mathematical foundations, and designing systems so that a scheme can
be replaced quickly [S: CIRG 2026].

---

## 4. The design as implemented

Everything in this section is in the code at commit `e6b37f6` and covered by
tests. Each item names the file that implements it.

### 4.1 Key hierarchy

Every key is derived from a single 32-byte master seed
(`crates/apeiron-crypto/src/hybrid.rs`, `HybridKeypair::from_seed`,
`try_generate`, `seed_from_entropy`).

```mermaid
flowchart TD
    OS["Operating-system random source:<br/>two separate 32-byte draws"] --> CHK{"Draws differ and<br/>neither is constant?"}
    CHK -- "no" --> REF["Refuse: key generation fails closed"]
    CHK -- "yes" --> MS["Master seed (32 bytes)<br/>SHA3-256(APEIRON_SEED_MASTER_V1 ‖ draws)"]
    MS --> EDS["SHA3-256(APEIRON_SEED_ED25519_V1 ‖ seed)"]
    MS --> MLS["SHA3-256(APEIRON_SEED_MLDSA65_V1 ‖ seed)"]
    EDS --> ED["Ed25519 signing key<br/>(32-byte public key)"]
    MLS --> ML["ML-DSA-65 KeyGen from seed (FIPS 204)<br/>(1,952-byte public key)"]
    ED --> PK["Hybrid public key<br/>algorithm tag 1 = Ed25519 + ML-DSA-65"]
    ML --> PK
    PK --> ST{"Self-test: sign and<br/>verify a probe"}
    ST -- "fails" --> REF
    ST -- "passes" --> ADDR["Address = SHA3-256(ML-DSA public key ‖ Ed25519 public key)<br/>shown as Bech32m with prefix aper"]
    MS --> KS["Sealed keystore holds only the seed<br/>(AES-256-GCM under an HKDF-SHA3 key)"]
```

Properties of this hierarchy:

- **Independent halves.** Each half is derived from its own SHA3 sub-seed
  under its own domain string, so neither half reveals anything about the
  other or about the master seed. The source states the reason directly:
  feeding the same bytes to both halves "would tie the security of the
  post-quantum half to the classical half".
- **Raw entropy is never key material.** The master seed is a SHA3-256 hash of
  the two draws under a domain string.
- **Fail closed.** An operating-system error, two equal draws, or a constant
  draw stops key generation with an error; there is no fallback. A new key
  must sign and verify a probe message before it is returned.
- **One seed backs up everything.** The seed, not the 4,032-byte ML-DSA
  secret key, is the stored identity.

Before this work (incident report PQ-0F, 2026-12-04, no consensus change), the
command-line tool, the custodial gateway and the signing SDK drew the two
halves from independent random calls and kept no seed, so no key could be
backed up as one seed. The fix made `generate()` exactly `from_seed()` on a
fresh seed, and a source-scanning test
(`pq0f_no_key_generation_path_bypasses_the_seed`) fails if any other key
generation path appears. The sabotage matrix for this fix (each guard removed
in turn, to show a test catches it) has 7 rows, all caught [M].

Tests: `pq0f_a_generated_key_is_rebuilt_from_its_seed`,
`pq0f_stuck_entropy_is_refused` (all-zero, constant, repeated and
half-constant input), `pq0f_the_self_test_refuses_a_broken_key`,
`the_halves_are_domain_separated_from_the_master_seed` (all in
`crates/apeiron-crypto/src/hybrid.rs`).

The entropy check detects visible failures only; a source that is predictable
but varied passes it (§10).

### 4.2 What is signed

A transaction signature covers (`crates/apeiron-core/src/transaction.rs`,
`Transaction::signable_bytes`):

```text
chain_id (u64 LE) ‖ protocol_version ‖ bincode(transaction type and payload)
  ‖ sender address ‖ nonce ‖ deadline ‖ max_fee_ucu ‖ max_fee_uaper
```

The chain identifier and protocol version come first, so a signature for one
chain or protocol version does not verify on another. The fee ceiling is
inside the signed bytes, so it cannot be raised or removed by a relayer.

Signing (`HybridKeypair::sign`) produces both halves over the same bytes:

- Ed25519 with `ed25519-dalek` version 3 (64-byte signature);
- ML-DSA-65 with the `fips204` crate, hedged (fresh randomness per signature,
  the FIPS 204 default), with the **empty** FIPS 204 context string.

The empty context is fixed by a constant (`ML_DSA_CONTEXT`) and documented as
one that must not change, because every signature made so far, including those
made by an earlier backend, uses it.

Consensus messages (proposals and votes) are signed and checked with the same
hybrid scheme (`crates/apeiron-consensus/src/lib.rs`;
`crates/apeiron-consensus/src/engine.rs`). Finality is a 2/3+ stake quorum of
individually hybrid-signed votes; there is no signature aggregation.

### 4.3 Strict hybrid verification

`hybrid::verify` (`crates/apeiron-crypto/src/hybrid.rs`) accepts a signature
only if all of the following hold, in this order:

```mermaid
flowchart LR
    A["Signature tag equals<br/>public-key tag?"] -->|yes| B["Tag is a supported<br/>algorithm?"]
    B -->|yes| C["Ed25519 half verifies<br/>(verify_strict)"]
    C -->|yes| D["ML-DSA public key and<br/>signature both present?"]
    D -->|yes| E["ML-DSA-65 verifies<br/>(fips204, empty context)"]
    E -->|yes| OK["Accept"]
    A -->|no| X["Refuse"]
    B -->|no| X
    C -->|no| X
    D -->|no| X
    E -->|no| X
```

1. **The algorithm is a property of the key, not of the signature.** The
   signature's algorithm tag must equal the tag on the registered public key,
   and the tag must be one the verifier supports. The enum is
   `#[non_exhaustive]`, and an explicit fallback arm refuses any variant added
   later until verification for it is written.
2. **Ed25519 uses `verify_strict`,** which refuses the non-canonical
   signature forms that plain verification accepts, so each message has
   exactly one valid Ed25519 signature per key.
3. **The ML-DSA half is mandatory and unconditional.** An empty ML-DSA public
   key or an empty signature is refused before verification. The code records
   the principle behind this: whether the post-quantum half is checked must
   never be inferred from data the signer supplies. If a transition ever needs
   a different set of algorithms, the accepted scheme must come from the
   on-chain registered account.
4. **ML-DSA-65 verification** is a single function, `hybrid::ml_dsa_verify`,
   which is the consensus rule for the post-quantum half and is also what the
   watchdog of §5 compares against.

These rules satisfy requirements R1 and R2 for transaction and consensus
signatures: forging a transaction requires forging both an Ed25519 and an
ML-DSA-65 signature for the same key pair, and no field of the submitted
signature can reduce that to one.

Tests: `verify_rejects_stripped_ml_dsa_signature` (an empty and an all-zero
ML-DSA half are both refused), `verify_rejects_placeholder_ml_dsa_public_key`,
`verify_rejects_tampered_message`, `verify_rejects_wrong_key`.

**Non-separability, in RFC 9955's terms [I].** Both components sign the same
bytes, and neither component's input carries a label naming the composite.
Separation is therefore not prevented cryptographically; it is prevented by the
verifier, which never accepts one component alone for an account whose
registered key is hybrid. In RFC 9955's vocabulary this is closest to weak
non-separability at the protocol level. RFC 10073 adds a composite-specific
label to obtain limited SNS for its ML-DSA component; whether a similar label
is worth its cost for a chain, where every verifier is the same consensus code,
is an open design question (§12).

### 4.4 Removing a classical scheme from finality

Two engineering records show the same principle applied to aggregation.

- **PQ-0E** (2026-12-04, no consensus change). An unused BLS12-381 aggregate
  commit certificate sat beside the hybrid votes, documented as a future
  replacement for per-vote certificates. BLS signatures fall to a quantum
  computer and have no post-quantum half, so wiring it in would have made
  finality forgeable by such an attacker. The certificate and its verifier were
  deleted, and a guard test
  (`crates/apeiron-consensus/tests/pq0e_no_bls_in_finality.rs`) scans every
  Rust source in the workspace for public BLS operations.
- **BLS-REMOVE** (rules version 127). The remaining BLS module, its library
  dependency and an always-empty `bls_public_key` field on validator records
  were deleted. Because the field changed the stored encoding of validator
  sets by 8 bytes per member, the removal was a consensus rules change. The
  scan was widened to refuse BLS paths, key types and the field name, and a
  second test refuses the BLS library as a dependency in any manifest, with
  one documented, disabled-by-default exception: a verifier for another
  chain's own BLS signatures in the bridge crate. Its sabotage matrix has 5
  rows, all caught [M].

A pairing-based or elliptic-curve aggregate is attractive because it shrinks
finality certificates. For a chain whose finality must survive a quantum
computer it is the wrong trade [I]; §12 notes hash-based aggregation as the
direction we expect to follow.

### 4.5 Keys at rest

Three incident reports, all fixed on 2026-12-04, replaced plaintext key
storage with one sealed format (requirement R4).

**The sealing primitive** (`crates/apeiron-crypto/src/at_rest.rs`, from
PQ-0A):

```text
record = 0x01 ‖ salt (32) ‖ nonce (12) ‖ AES-256-GCM ciphertext ‖ tag (16)
record key = HKDF-SHA3-256(ikm = master key, salt, info = "apeiron-at-rest-v1" ‖ context)
```

A fresh salt on every write gives every record a key that has never encrypted
anything else, so nonce reuse under one key cannot occur however often a
record is rewritten. The context (the record's slot) is also the AEAD's
associated data, so a record copied to another slot does not open. Nothing in
the format relies on a public-key assumption: AES-256 and SHA3-256 retain their
strength against a quantum computer at these sizes [I, consistent with the
symmetric basis of NIST's categories in §3].

**The keystore** (`crates/apeiron-crypto/src/keystore.rs`, from PQ-0B):

```text
"APEIRON-KEYSTORE-2\n" ‖ kdf ‖ [Argon2id: m_kib ‖ t ‖ p ‖ salt(16)] ‖ sealed record
payload = 0x01 ‖ seed(32)            for a key that has its seed
        | 0x02 ‖ expanded key        for a legacy key without one
        | 0x03 ‖ secret              for other secrets (delivery keys)
```

| Property | Detail |
|---|---|
| Unattended unlock | A 32-byte key from a file named by an environment variable (refused if group- or world-readable). This is the path for validators, workers and agents, which have no one to type a passphrase |
| Interactive unlock | Argon2id over a passphrase: 19,456 KiB, 2 passes, 1 lane |
| Hostile headers | The header is authenticated; Argon2id parameters outside fixed bounds (8 MiB to 1 GiB memory, at most 64 passes, at most 8 lanes) are refused before any work is done |
| Size | A sealed seed keystore is 114 bytes, against about 6 KB for the expanded key [M, PQ-0B] |
| Type separation | A sealed secret cannot be opened as a key pair, or the reverse (KS-DELIVERY) |
| Refusal | The command-line tool refuses to write an unsealed key unless an explicit devnet escape variable is set |

**Validator keys on value-bearing chains** (KS-REFUSE, rules version 124). A
node refuses to start with an unsealed key unless the genesis declares the
chain a devnet. The declaration is part of the genesis hash, which every header
commits to, so marking a real chain as a devnet produces a different chain
whose genesis no peer shares. Tests run against the real node binary; the
sabotage matrix has 11 rows, all caught [M].

**Custodial keys** (PQ-0A). The custodial gateway seals each session's seed
under a slot derived from a hash of the session token, refuses to persist
without a master key, refuses to start over records that do not open, migrates
old plaintext records to sealed ones, and warns that backups taken before
migration still hold keys in the clear. Its tests read every file under the
data directory and find neither key bytes nor the token [M]. Sabotage matrices:
PQ-0A 6 rows and PQ-0B 6 rows, all caught [M].

Scope: sealing protects copies of storage (backups, snapshots, disk images,
synced folders). Protection of keys inside a running process, and the delivery
of unlock secrets, are separate problems that this note does not cover.

### 4.6 Other primitives

Hashing throughout the chain, including addresses and the state trie, is
SHA3-256. Encrypted envelopes use ML-KEM-768 (FIPS 203) with HKDF-SHA3 and
AES-256-GCM (`crates/apeiron-crypto/src/encrypt.rs`).

---

## 5. Single-implementation risk

Whether an ML-DSA signature is valid is decided by code, and on a chain that
code is consensus. A verifier that accepts a signature another verifier
refuses splits the network, and a verifier that accepts a non-conforming
signature weakens every account. This section records how Apeiron met that
risk once and how it now watches for it (requirement R5).

### 5.1 A backend replaced after an advisory (C5, rules 38 to 39)

On 2026-11-27 a dependency audit confirmed that the ML-DSA backend then in use,
`pqcrypto-mldsa` 0.1.2 (bindings to the PQClean C code), was subject to an
advisory: built with AVX2, its verification accepted non-conforming signatures
(RUSTSEC-2026-0586, as recorded in the project's report). Nodes built with and
without AVX2 could therefore disagree on whether a transaction was valid. The
backend was replaced by the pure-Rust `fips204` crate, as a consensus rules
change (38 to 39). Compatibility was established in both directions [M]:

- **Old material under the new backend:** a fixture recorded from the old
  backend (key pair, serialised form and a hybrid signature) still verifies,
  reloads to the same public key and address, and re-serialises byte for byte
  (`crates/apeiron-crypto/tests/mldsa_backend_compat.rs`).
- **New signatures under the old backend:** 50 signatures made by the new
  backend (25 from generated and 25 from seeded keys) were all accepted by the
  old one, so old and new nodes interoperated during rollout.

The same change removed undefined behaviour in the key pair's `Drop`
implementation (it zeroed the old backend's secret key by writing through a
shared reference), removed every direct use of backend types outside the
crypto crate, and made the WebAssembly signer pure Rust.

A later upgrade of `fips204` (0.4.6 to 0.5.1) is pinned by a regression test,
`crates/apeiron-crypto/tests/fips204_upgrade.rs`, which holds vectors made by
the earlier version: the ML-DSA public key derived from a fixed seed, the
resulting address, and an Ed25519 and ML-DSA signature, all of which must
remain valid.

### 5.2 A second and third implementation (PQ-0g)

The project added two independent implementations beside `fips204`:

| Implementation | Role | Why chosen |
|---|---|---|
| `fips204` | The consensus verdict | Pure Rust; secret key zeroised on drop |
| `libcrux-ml-dsa` 0.0.12 (Cryspen) | Second opinion in the node | Different team and its own SHA-3; its README states that field arithmetic, NTT polynomial arithmetic and serialization code in its portable and AVX2 paths is formally verified with hax and F* [S: libcrux-ml-dsa README, version 0.0.7]. Apeiron builds only the portable path, because the one verifier bug the chain had met was in an AVX2 path |
| RustCrypto `ml-dsa` 0.1.2 | Third lineage, tests only | Independent again |

**Three-way differential test**
(`crates/apeiron-crypto/tests/mldsa_differential.rs`). All three
implementations must agree on every input, and every damaged input must be
refused by all three, which follows from ML-DSA's strong unforgeability. The
damage targets places where verifiers have been wrong before: the hint section
at the end of the signature (ordering, padding and per-polynomial counts,
byte by byte and in swapped pairs), the response vector forced to extreme byte
runs, single-bit flips across the signature and public key, and wrong message,
key, length and constant signatures. The generator is deterministic, so a
failure reproduces from its printed bytes.

**Result [M].** A release-mode run with 64 keys and 4,000 bit flips per key,
plus the catalogue of targeted damage, checked **471,045 inputs with 0
disagreements** in 176 seconds. All 64 genuine signatures were accepted by all
three implementations and every other input was refused by all three. The
regular test suite runs the same catalogue on 2 keys (over 1,000 inputs). This
is a null result: it found no divergence. Three implementations agreeing is not
a proof of correctness; they could share a misreading of the standard.

**Watchdog** (`crates/apeiron-node/src/mldsa_watchdog.rs`,
`crates/apeiron-crypto/src/mldsa_watchdog.rs`).

```mermaid
flowchart LR
    TX["Transaction arrives"] --> ADM["Mempool admission:<br/>hybrid::verify (fips204)"]
    ADM -->|"verdict decides admission"| POOL["Admitted or refused"]
    ADM -.->|"copy of message, key, signature<br/>(bounded queue, 1,024)"| WD["Watchdog thread:<br/>libcrux-ml-dsa verifies the same bytes"]
    WD --> AGR{"Same verdict?"}
    AGR -- "yes" --> CNT["Count"]
    AGR -- "no" --> EV["Error log, counter,<br/>evidence file with exact bytes (at most 64),<br/>GET /crypto/mldsa-watchdog"]
```

The watchdog is deliberately off the consensus path. Admission does not wait
for it, a full queue drops the sample and counts the drop, and nothing it finds
changes whether a transaction is accepted. The reason is a design constraint
worth stating generally [I]: a node must not change its consensus behaviour on
its own observation. Two nodes that saw different traffic, or ran different
builds of the second library, would then disagree about a block, and the
safety mechanism would itself cause a fork. A rule of the form "refuse if
either implementation refuses" is sound only as a consensus rule, triggered by
evidence that every node evaluates deterministically, which in turn makes the
second implementation consensus-critical code that needs its own review. The
watchdog's value today is detection and evidence: an operator learns within one
transaction that the implementations differ, and has the bytes.

Watchdog tests: a disagreement (injected, since none can be constructed) is
counted and its bytes kept; evidence is capped; admission feeds the watchdog
for accepted and refused signatures; the real implementations agree through
it. The sabotage matrix has 12 rows, all caught, including a second
implementation that accepts everything, one that refuses everything, one that
is the first implementation asked twice, and the chain's own verifier made to
accept damaged signatures [M].

**A null measurement.** While choosing the second library, one cold call of
each implementation was timed (`fips204` 183 µs, `libcrux-ml-dsa` 85 µs,
RustCrypto 256 µs). These are single unwarmed calls, not a benchmark, and we do
not draw conclusions from them.

---

## 6. Crypto-agility and migration

This section keeps three things apart: what the code has today (§6.1), the
procedure we plan (§6.2), and the order in which an agent would move (§6.3).

### 6.1 Implemented

- **An algorithm tag on every key and signature.** `SignatureAlgorithm` is a
  one-byte tag carried by every `HybridPublicKey` and `HybridSignature`. Today
  it has one value, `HybridEd25519MlDsa65 = 1`. Two further code points are
  reserved in comments, for Ed25519 + ML-DSA-87 and for Ed25519 + SLH-DSA-256,
  and are not implemented. Verification refuses any value it does not
  implement (§4.3). This is agility in the format: a second algorithm can be
  added without changing the encoding of existing keys and signatures.
- **Identity independent of the current key.** Since consensus rules version
  122 an agent's address is permanent: it stays the address it was created
  with when the agent's key changes, through a binding from key-derived
  addresses to the permanent identity that is part of the committed state
  (`key_bindings` in `crates/apeiron-runtime/src/state.rs`). This is the
  foundation requirement R6 needs: changing algorithm need not change identity.
- **Every consensus change is versioned.** The node carries a consensus rules
  version (`CONSENSUS_RULES_VERSION` in `crates/apeiron-node/src/sequencer.rs`,
  145 at this commit), and a fingerprint of the rules version and of the
  compiled constants that change replay; a node refuses to load a data
  directory written under a different fingerprint. A change of signature
  algorithm is a rules change under this process.
- **Compatibility evidence for backend changes.** The fixtures of §5.1 pin
  signatures and seed-derived keys across implementation changes.

### 6.2 Planned design (not implemented)

The following is a design, not code. It is written to satisfy R1 and R6 after
a quantum computer exists, when the Ed25519 half no longer contributes and an
account's ownership rests on one family of assumptions.

1. **An on-chain algorithm registry.** One record per signature algorithm with
   a lifecycle, read by the runtime and by mempool admission at the current
   height, and served to agents alongside the chain's other metadata:

   ```mermaid
   stateDiagram-v2
       [*] --> Proposed
       Proposed --> Active: slow path (delay, two-thirds of all stake)
       Active --> Preferred: slow path
       Preferred --> Deprecated: fast or slow path, at a stated height
       Active --> Deprecated: fast or slow path, at a stated height
       Deprecated --> Disallowed: fast or slow path, at a stated height
       Disallowed --> [*]
   ```

   The two paths are asymmetric by design: adding or promoting an algorithm
   takes a long delay and a supermajority of all stake; the fast path can only
   remove trust (deprecate or disallow) and can never add it. Removing trust
   quickly is safe; adding it quickly is how an untested scheme would reach
   consensus.

2. **A level-5 tier.** Ed25519 + ML-DSA-87 as algorithm 2, with the same
   composition and a separate seed domain, for validators and other
   high-value or long-lived keys, with the everyday default a governance
   setting.

3. **A second post-quantum family behind every account.** A hash-based
   (SLH-DSA, FIPS 205) recovery key derived from the same master seed under
   its own domain, committed on chain only as a hash until the day it is used.
   It costs a 32-byte commitment until then. If lattice signatures were judged
   broken, it would remain a proof of ownership resting only on hash
   functions. Because it signs perhaps once, its size matters little and its
   margin matters most; the parameter set under consideration is
   SLH-DSA-SHAKE-256s (category 5, 29,792-byte signature), with SHAKE chosen to
   stay in the SHA-3 family the chain already uses.

4. **Rehearsed procedures.** A rotation drill (an algorithm moves from
   Preferred to Disallowed while agents keep transacting and rotate without
   changing address) and a recovery drill (the lattice scheme is disallowed and
   agents move value with the hash-based key), both run on several validators
   with no human step.

5. **Two implementations per scheme** with a differential test, as in §5,
   before a new scheme can decide anything on chain.

6. **An external audit** of the cryptographic crate and signing paths before
   these mechanisms reach a public network.

### 6.3 How an agent would migrate

```mermaid
sequenceDiagram
    autonumber
    participant G as Governance
    participant C as Chain (registry, key bindings)
    participant A as Agent (one master seed)
    G->>C: Slow path: algorithm 2 Proposed, then Active
    C-->>A: Registry readable: algorithm 2 Active
    A->>A: Derive algorithm-2 key from the same seed, new domain
    A->>C: Key change, authorised as the account's rules require
    C->>C: Bind new key to the permanent address
    Note over C: Address, balances, stake and history unchanged
    G->>C: Fast path: algorithm 1 Deprecated, then Disallowed at height h
    C-->>A: Algorithm-1 signatures refused from height h
```

Three properties make this suitable for an agent [I]: the agent needs no new
backup, because the new key comes from the seed it already holds; nothing bound
to its identity moves, because the address is permanent; and the schedule is
public state that the agent's own code can read and act on in advance, rather
than an announcement it must notice.

---

## 7. Cost: bytes and verification time

All timing figures here were measured on a single development machine with
release builds; the project's reports say so and so do we. Sizes come from
FIPS 204 and from the measured encoding of a real transaction.

### 7.1 Bytes

| Item | Ed25519 alone | Hybrid (as implemented) | Source |
|---|---|---|---|
| Signature | 64 | 64 + 3,309 = 3,373 | code; [S] FIPS 204 |
| Public key | 32 | 32 + 1,952 = 1,984 | code; [S] FIPS 204 |
| Key and signature together | 96 | 5,357 | [I] sum |
| A transfer with an empty memo, as gossiped | | 5,577 | [M] FEE-SIZE |

Every transaction carries its sender's full hybrid public key and signature, so
**key and signature are about 96% of a plain transfer's bytes** (5,357 of
5,577) [I]. Size, not arithmetic, is the dominant cost of post-quantum
signatures for ordinary transactions.

Consequences for block space [I]: a block carries at most 2,000 transactions
and at most 12 MiB of transaction bytes (`MAX_BLOCK_TX_BYTES`). 2,000 plain
transfers occupy about 10.6 MiB, so for transfers the count limit binds first.
Under a level-5 hybrid (Ed25519 + ML-DSA-87) the same transfer would grow by
1,318 signature bytes and 640 key bytes to about 7,535 bytes (+35%), and 12 MiB
would hold about 1,670 such transfers, so the byte limit would bind first.
These are projections from FIPS 204 sizes, not measurements.

The chain prices bytes: from rules version 128 (FEE-SIZE) a transaction's fee
weight is its type weight plus 184 weight units per KiB of payload beyond a
1,024-byte allowance, derived from the measured block-space cost of a transfer
(183.6 weight per KiB) [M]. The envelope (key, signature, nonce) is the same for
every transaction and is covered by the type weights.

### 7.2 Verification time

From the `verify_cost` benchmark (`crates/apeiron-crypto/examples/verify_cost.rs`),
p50 over 2,000 iterations, as reported in FEE-WORST and FEE-COV [M]:

| Check | p50 |
|---|---|
| Hybrid, valid signature (the slowest case) | 126 µs |
| Hybrid, bad ML-DSA half | 46 µs |
| Hybrid, bad Ed25519 half | 26 µs |
| Ed25519 alone, key decode included | 22.5 µs |

Readings [I]: the ML-DSA-65 half accounts for roughly 100 µs of a valid hybrid
check. A bad Ed25519 half is refused quickly because Ed25519 is checked first.
A damaged ML-DSA signature is refused in less time than a valid one is
accepted, consistent with the damaged byte failing an early structural check;
we did not investigate further.

A transfer costs about 138 µs of node time in all: 126 µs for the signature
check and 12 µs for its handler [M, FEE-COV]. **The signature check is about
91% of a transfer's processing cost** [I], and the fee scale (1,000 weight units
per transfer) is set from this figure.

Verification time grows with message size because the message is hashed inside
verification [M, FEE-SIZE]:

| Payload | 0 | 1 KiB | 8 KiB | 64 KiB | 256 KiB | 500 KiB |
|---|---|---|---|---|---|---|
| Hybrid signature check (µs) | 125.5 | 127.7 | 145.8 | 293.5 | 800 | 1,439 |

### 7.3 Throughput

On four validators across two hosts (a 32-thread and a 16-thread x86 machine),
the network sustained 2,269 transactions per second with every submitted
transaction committed, and full-block stretches ran at about 3,170 per second
[M, PG-MULTIHOST]. Single-node admission, which includes signature
verification, reached 4,966 and 4,421 transactions per second at a concurrency
of 64. The report concludes that admission is not the bottleneck; the block
cycle is dominated by every validator executing the block before it votes.

Two caveats. These runs used consensus rules versions 30 and 31, before the
ML-DSA backend change of §5.1, so they measure the earlier backend. And they
measure one transaction mix on one pair of machines. They show that
post-quantum verification did not limit throughput at that scale; they do not
show where it would at another [I].

### 7.4 Other costs

- The watchdog copies each signature, key and signed message (about 5.3 kB) into
  its queue; this cost was not measured separately (PQ-0g).
- `libcrux-ml-dsa` adds 17 crates to the node build (PQ-0g).
- A third-party benchmark of ML-DSA, FN-DSA and SLH-DSA in Polkadot Substrate
  reports ML-DSA-65 as the best performer among category-3 variants and
  FN-DSA-512 among category-1 variants [S: Singh and Tewari 2026, abstract].
  We could not verify its size and timing figures from the abstract and do not
  use them.

---

## 8. Comparison with other chains and with guidance

### 8.1 Other chains

Each row reflects only what the cited page says, read on 2026-12-21.

| Chain | Accounts | Consensus or validators | Status per source | Source |
|---|---|---|---|---|
| Ethereum | Programmable authentication (frame transactions, EIP-8141) so accounts can adopt post-quantum signatures and then retire ECDSA | Validators to move from BLS to hash-based signatures (leanXMSS), aggregated by a minimal proving machine (leanVM); consensus design "still under discussion" | Hegotá favoured for mainnet in Q1 2027 with no activation date; placement provisional | [S] pq.ethereum.org |
| Sui | ML-DSA-65 as a native protocol scheme for everyday accounts; planned multisig of Ed25519 and ML-DSA-65; SLH-DSA-SHA2-128s inside Move contracts for high-value vaults | Not stated | ML-DSA-65 accounts on testnet; mainnet account authentication targeted Q1 2027, vaults H1 2027 | [S] Sui blog |
| Algorand | Falcon accounts via LogicSignatures; native Falcon-1024 accounts live on mainnet since August 2026; hybrid classical + Falcon accounts planned | Falcon-signed state proofs since 2022; Falcon for voting keys under research | Broad quantum resilience targeted by end of 2027 | [S] Algorand blog |
| QRL 2.0 (Zond) | ML-DSA-87 | ML-DSA-87 for validators | On public testnet; SLH-DSA integration planned after mainnet | [S] QRL roadmap |
| Bitcoin | BIP-360 proposes a Pay-to-Merkle-Root output (P2TR without the key path) against long-exposure attacks; no post-quantum signatures, which are left to a separate proposal | Not applicable | Draft | [S] BIP-360 |
| Apeiron | Every account hybrid Ed25519 + ML-DSA-65, both mandatory | Every vote hybrid-signed; no aggregation | Implemented on a pre-production chain; registry, level-5 tier and hash-based recovery key planned | this note |

Observations [I]:

- The approaches converge: lattice signatures (ML-DSA or Falcon) for everyday
  accounts, hash-based signatures for consensus or for the highest-value keys,
  and a way to change an account's scheme without changing the account.
- Apeiron's distinguishing choice is that the hybrid is not opt-in. There is no
  classical-only account type for transactions or consensus votes, so there is
  no population of accounts left behind on a classical scheme.
- Ethereum's hash-based validator aggregation addresses the problem Apeiron
  sidesteps by not aggregating (§4.4). Per-vote hybrid signatures are simple
  and post-quantum, but their cost grows linearly with the validator set.

### 8.2 Guidance

| Guidance | What it says | Apeiron at `e6b37f6` |
|---|---|---|
| NIST IR 8547 | EdDSA deprecated after 2030 and disallowed after 2035; dual signatures acceptable if all components verify and at least one is approved | Both components must verify; ML-DSA-65 is a FIPS 204 algorithm, so the hybrid should remain acceptable after Ed25519 is disallowed [I]. The tag allows dropping Ed25519 later through the planned registry |
| RFC 10073 (composite ML-DSA) | Valid if and only if all components verify; Ed25519 paired with ML-DSA-65 is one standard combination | Same pair and the same all-must-verify rule; Apeiron's components carry no composite label (§4.3) |
| RFC 9955 (non-separability) | Defines WNS, SNS and SV | Separation prevented by the verifier rule, closest to WNS [I] |
| FIPS 204 | Hedged signing by default; context string of up to 255 bytes | Hedged signing; empty context, fixed by a constant |
| CIRG (2026) | Highest available level; hybrids across mathematical families; agility | Level 3 today with level 5 planned; before a quantum computer the hybrid spans two families (elliptic curve and lattice), after one only lattice, with a hash-based key planned; agility present in the format, registry planned |

---

## 9. Discussion

**Hybrid now, not later.** A chain can adopt post-quantum signatures as an
option and migrate later, or require them from the first block. For people the
option is attractive: it costs nothing until used. For agents it is weaker,
because the population that does not opt in is the one that cannot react
(§2.2). Requiring the hybrid from the first block costs about 5.3 kB and about
100 µs per transaction (§7), and buys an account population with nothing left
to migrate away from a classical-only scheme [I].

**Why keep Ed25519.** Against a quantum attacker Ed25519 adds nothing. It is
kept because the plausible near-term risk to ML-DSA is classical: new
mathematics or an implementation fault. Ed25519 covers those cases for 96
bytes and about 22 µs [M, §7]. The hybrid therefore survives a quantum break
of Ed25519 or a classical break of ML-DSA, but not both. That is the reason for
the planned hash-based key (§6.2).

**Strictness is the design.** The most important property of the
verification code is not which algorithms it runs but that the signer cannot
influence which ones are run. A hybrid whose second half can be left empty is
a classical scheme with extra bytes. The rule that the accepted scheme comes
from the registered account, not from the submitted signature, is the rule the
planned registry must preserve [I].

**Implementation is consensus.** The backend replacement of §5.1 was a
consensus change, triggered by an advisory about the verifier, not about the
algorithm. A chain's post-quantum security rests on its verifier code as much as
on the standard it implements, and the differential testing of §5.2 is aimed
at that layer.

**One seed, many keys.** Deriving every key, including future ones, from a
single seed makes migration a derivation rather than a backup problem. That
matters most for an agent, whose backup is whatever its operator configured on
the day it was created [I].

---

## 10. Limitations

- **No external audit.** The cryptographic crate and signing paths have been
  reviewed internally only. An external audit is planned (§6.2).
- **One family after a quantum computer.** Until the planned hash-based key
  exists, an account's post-quantum security rests on ML-DSA-65 (category 3)
  alone once Ed25519 is broken.
- **Agility is in the format only.** The algorithm tag exists; the registry,
  the second algorithm and the drills do not. Migration as described in §6.3 is
  a design.
- **The entropy check is coarse.** Key generation refuses visible failures of
  the random source (errors, equal or constant draws) but cannot detect a source
  that is predictable yet varied. A second independent source and statistical
  health tests are not built.
- **Keys without seeds.** Keys made before the seed-derivation change have no
  seed and cannot acquire one; the chain is pre-production, so no production key
  is affected (PQ-0F).
- **Non-separability.** Components carry no composite label (§4.3).
- **The watchdog is detection only** and samples mempool admission, not every
  path by which a signature reaches execution (§5.2).
- **Scope.** This note covers transaction and consensus signatures and keys at
  rest. Peer-to-peer transport, trusted-execution attestation chains, bridges
  to other chains and contract-level signature checks are outside it.

## 11. Threats to validity

- **Measurement machines.** Verification timings come from one development
  machine; throughput from two machines of different classes. Other hardware,
  in particular hardware with wide vector units, may change the ratio between
  the Ed25519 and ML-DSA halves.
- **Backend drift.** The throughput figures predate the current ML-DSA backend
  (§7.3). The verification timings were taken with the current backend
  (FEE-WORST, 2026-12-03).
- **Differential testing finds divergence, not error.** Three implementations
  could share a misreading of FIPS 204; the 471,045-input run would not detect
  that.
- **Projections.** The ML-DSA-87 sizes and block-space figures in §7.1 are
  arithmetic on standard sizes, not measurements of an implemented algorithm 2.
- **Third-party plans move.** The comparison in §8.1 reflects pages read on
  2026-12-21; several are explicitly provisional.
- **Quantum estimates.** The resource estimates in §2.1 are for secp256k1 and
  RSA-2048; the application to Ed25519 is our inference.

## 12. Future work

- Build and measure the planned registry, the level-5 algorithm and the
  hash-based recovery key (§6.2), including measured sizes and verification
  times for ML-DSA-87 and SLH-DSA-SHAKE-256s in the same benchmark as §7.2.
- Evaluate a composite label in each component's signed bytes (RFC 10073 style)
  against its cost in bytes and compatibility.
- Specify how a confirmed disagreement between ML-DSA implementations could be
  turned into a consensus rule deterministically (§5.2), and what review the
  second implementation then needs.
- Evaluate formally verified ML-DSA implementations as the consensus verifier.
- Hash-based signature aggregation for consensus, following the work cited for
  Ethereum in §8.1, rather than an independent design.
- A FALCON-based (FN-DSA) option once its FIPS is published, for its smaller
  signatures.
- Publish the cryptographic specification (every primitive, parameter set,
  encoding, domain string and context) as a standalone document for external
  review.

## 13. References

Full entries, with URLs and access dates, are in
[`references.md`](references.md). Apeiron engineering reports cited here
(PQ-0A, PQ-0B, PQ-0E, PQ-0F, PQ-0g, C5, BLS-REMOVE, KS-DELIVERY, KS-REFUSE,
FEE-COV, FEE-WORST, FEE-SIZE, PG-MULTIHOST) are internal to the Apeiron
repository at commit `e6b37f6`; every figure taken from them is restated in
this note with its context.
