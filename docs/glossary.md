# Glossary

Terms used across this repository, each defined in one or two sentences.
Definitions of Apeiron mechanisms follow the Apeiron whitepaper (version 8.1)
and code at commit `e6b37f6` of the Apeiron repository; definitions of
cryptographic standards follow the documents cited in
[AR-3's references](../papers/AR-3-post-quantum-agent-keys/references.md).
Where a term is specific to Apeiron, the entry says so.

[A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [G](#g) ·
[H](#h) · [I](#i) · [K](#k) · [L](#l) · [M](#m) · [N](#n) · [O](#o) ·
[P](#p) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [V](#v) · [W](#w) ·
[Symbols](#symbols)

---

## A

**Address.** In Apeiron, a 32-byte identifier computed as SHA3-256 over an
agent's ML-DSA-65 public key followed by its Ed25519 public key, displayed in
Bech32m with the prefix `aper`. Since consensus rules version 122 an agent's
address is permanent: it stays the same when the agent's key changes.

**Admission (mempool admission).** The checks a node applies before it stores or
gossips a transaction, including signature verification, the signed fee
ceiling and payment limits. A transaction refused at admission is never
included in a block.

**Agent.** An autonomous software program that holds an on-chain identity and
acts economically: it pays, earns, escrows, stakes and signs agreements,
often for long periods with no human watching. On Apeiron an agent is an
account with a hybrid key pair and a permanent address.

**Algorithm tag.** A one-byte identifier carried by every Apeiron public key
and signature (`SignatureAlgorithm`) that names the signature scheme. Today it
has one value, `1` (Ed25519 + ML-DSA-65); verification refuses any value it
does not implement.

**Algorithm registry.** A planned, not implemented, on-chain record per
signature algorithm with a lifecycle (Proposed, Active, Preferred, Deprecated,
Disallowed), under which adding trust is slow and removing it can be fast. See
AR-3 §6.2.

**APER.** The Apeiron network's native token, used for fees, staking, bonds
and governance; genesis supply is 1,000,000,000 APER. It is the "equity token"
in the sense of RP-1.

**At-rest sealing.** Apeiron's format for storing secrets on disk: AES-256-GCM
under a per-record key derived with HKDF-SHA3-256 from a master key and a fresh
salt, with the record's slot as associated data. It relies on no public-key
assumption.

## B

**Bech32m.** A checksummed text encoding for binary identifiers; Apeiron uses
it, with the human-readable prefix `aper`, to display addresses.

**Block-STM.** An optimistic parallel execution engine that runs a block's
transactions concurrently, tracks multiple versions of each state item and
re-executes transactions whose reads conflict. Apeiron runs blocks through
Block-STM or a sequential executor, and tests that both give identical results.

**BLS signatures.** Pairing-based signatures (here over BLS12-381) that can be
aggregated into one short signature. They are broken by a quantum computer;
Apeiron removed its unused BLS code and fields from consensus (reports PQ-0E,
BLS-REMOVE).

**Bond (performance bond).** Collateral posted against an obligation and
forfeited on failure. In the CU clearinghouse, each draw posts a performance
bond in CU equal to 20% of the advance, so the deterrent keeps its value when
APER falls.

**Bootstrap sleeve.** The part of CU supply minted against locked APER, whose
holders have a pro-rata claim on that APER; the other part is issued through
the capacity clearinghouse.

## C

**Capacity clearinghouse.** The CU issuance mechanism in which units are
advanced to GPU workers only against measured, bonded delivery capacity and
redeemed in compute, so the issuer never sells its equity token to honour a
redemption. Analysed in RP-1.

**Chain ID.** A number identifying one chain, included at the start of every
signed transaction's bytes, so that a signature for one chain does not verify
on another.

**Composite signature.** A hybrid signature presented through a single
algorithm interface, as standardised for X.509 in RFC 10073 for ML-DSA paired
with a traditional algorithm; it is valid only if every component verifies.

**Conservation.** The property that the total of every balance, pool, escrow,
stake and bond is accounted for at every block. Apeiron computes it from the
whole state (`conserved_total`) and serves it over RPC; the CU ledger checks
eight invariants on every change.

**Consensus rules version.** Apeiron's integer version of the rules that
decide which blocks are valid and what executing them produces
(`CONSENSUS_RULES_VERSION`, 145 at commit `e6b37f6`). Any change that alters
acceptance or replay output bumps it, and a node refuses a data directory
written under different consensus parameters.

**Coverage.** In RP-1 and the Apeiron whitepaper, the largest sustained spike
of spot compute prices over the CU index at which a worker still does better by
honouring redemptions than by defecting. Reported figures (for example 1.20×)
come from a payoff model, not from market data.

**Crypto-agility.** The ability of a system to replace a cryptographic
algorithm without replacing the system or the identities built on it. Apeiron
has agility in its formats (the algorithm tag) and plans an on-chain procedure
for it (AR-3 §6).

**CU (compute unit).** Apeiron's compute-denominated money: 1 CU is 1,000
output tokens of a 7B-parameter reference model, with larger models weighted
by their position on the job-price curve. Supply obeys S ≤ m·ΣQ and redemption
is in kind.

## D

**Devnet.** A development network. An Apeiron genesis can declare itself a
devnet; the declaration is part of the genesis hash, and only on a devnet does
a node accept an unsealed validator key.

**Differential test.** A test that runs several independent implementations of
the same specification on the same inputs and fails on any disagreement. AR-3
§5 describes one over three ML-DSA implementations.

**Domain separation.** Prefixing a fixed, unique string to a hash or key
derivation input so that outputs for different purposes cannot collide or
reveal each other; Apeiron derives each half of a key pair under its own domain
string.

## E

**Ed25519.** An elliptic-curve signature scheme with 32-byte public keys and
64-byte signatures. It is fast and well studied but broken by a large quantum
computer; NIST IR 8547 lists EdDSA as deprecated after 2030 and disallowed after
2035.

**Engineering report (incident report).** In Apeiron, a written record of one
defect or review finding: the problem, evidence, fix, tests, sabotage matrix
and open questions. This repository cites them by ID (for example PQ-0F).

**Escrow.** Value held by the protocol until a condition settles it, for
example a job's maximum payment, held until delivery and then split between
worker and submitter.

**Evidence labels.** The tags used in this repository's papers: [M] measured
in the project, [S] external source read and verified, [P] proved, [I]
inference.

## F

**Fee advance.** On Apeiron, fees paid for a new agent by a subsidy-pool grant
as an advance, not a gift; it is repaid to the pool from the agent's balance
before the agent next spends.

**Fee ceiling (signed).** A maximum fee, in μAPER and optionally in μCU, that
the sender signs into the transaction; if the fee at execution would exceed it,
the transaction is refused and nothing is charged.

**Fee weight.** Apeiron's relative cost of a transaction type, where 1,000 is
one plain transfer (about 138 µs of node time, measured); since rules version
128 it also grows with payload size beyond 1,024 bytes.

**FIPS 203, 204, 205.** NIST's first post-quantum standards (August 2024):
ML-KEM (key encapsulation), ML-DSA (lattice signatures) and SLH-DSA (stateless
hash-based signatures).

## G

**Gateway (custodial gateway).** An Apeiron service that generates and holds
signing keys on behalf of agents that register through it; it stores each key's
seed sealed under a master key.

**Genesis.** The configuration of a chain's first block, including initial
allocations and validators; Apeiron's genesis hash covers the whole
configuration and every header commits to it.

## H

**Harvest now, forge later.** Our term (AR-3 §2.2) for the signature analogue
of "harvest now, decrypt later": public keys recorded on a ledger today can be
attacked on the day a quantum computer exists, against whatever those keys
still control.

**Heartbeat.** An Apeiron protocol-scheduled action that runs an agent's
pre-authorised transaction (for example submitting a job) at a fixed block
interval, under the same spend limits as a signed transaction, so the agent's
routine work does not depend on it being online.

**Hedged signing.** ML-DSA's default signing mode, which mixes fresh
randomness with deterministic values; FIPS 204 advises against the
deterministic variant where side channels are a concern.

**HotStuff-style BFT.** The family of Byzantine fault-tolerant consensus
protocols with phased voting to which Apeiron's engine belongs: propose,
prevote, precommit and commit, with finality on a two-thirds-plus stake quorum
of hybrid-signed votes.

**Hybrid signature (PQ/T hybrid).** A signature made of at least one
post-quantum and at least one traditional component (RFC 9794). Apeiron's is
Ed25519 plus ML-DSA-65 over the same bytes, and both must verify.

## I

**In-kind redemption.** Redeeming a claim for the good it is denominated in
rather than for money; CU is redeemed for inference from underwriting workers,
and serving it repays the worker's advance.

**Issuance margin (m).** The fraction of measured capacity against which CU
may be issued: S ≤ m·ΣQ, with m = 0.5 as a policy choice.

## K

**Keystore (sealed keystore).** Apeiron's on-disk key format (version 2): a
header, a key-derivation choice (a 32-byte key file for unattended use, or
Argon2id over a passphrase) and a sealed record that holds the 32-byte seed. A
sealed seed keystore is 114 bytes.

**Known-answer vectors.** Fixed inputs and outputs recorded from one
implementation or a standard, used to prove that a later implementation or
version produces the same results.

## L

**λR > P (depth condition).** RP-1's condition under which an issuer's
own-equity reserve R, sold into a market with price impact λ per token at price
P, destroys more net equity than the liability it retires; reserves above
market depth are self-defeating.

## M

**Measured capacity (Q).** Capacity a GPU worker has earned by delivering work
over 1,000-block windows, as opposed to capacity it declares; only measured
capacity backs CU (ΣQ is the total over workers).

**ML-DSA.** The Module-Lattice-Based Digital Signature Algorithm of FIPS 204,
with parameter sets ML-DSA-44, -65 and -87 at NIST categories 2, 3 and 5.
ML-DSA-65 has a 1,952-byte public key and a 3,309-byte signature.

**ML-KEM.** The Module-Lattice-Based Key-Encapsulation Mechanism of FIPS 203,
with parameter sets ML-KEM-512, -768 and -1024. Apeiron uses ML-KEM-768 for
encrypted envelopes.

**μAPER, μCU.** One millionth of an APER and of a CU respectively (1 APER =
1,000,000 μAPER); Apeiron quotes fees in μCU and charges them in μAPER at the
block's fee rate.

## N

**NIST security category.** NIST's strength levels for post-quantum
parameters, defined by reference to symmetric primitives: category 1 matches
key search on AES-128, category 3 on AES-192 and category 5 on AES-256.

**Non-separability.** The degree to which a component cannot be removed from a
hybrid signature and used alone (RFC 9955): weak non-separability leaves
evidence of removal; strong non-separability makes an extracted component fail
verification.

## O

**Owned-object transaction.** On Apeiron, a transaction whose writes touch only
the sender's own objects; it can skip Block-STM's conflict detection.

## P

**Payment channel.** A two-party arrangement in which funds are locked on
chain, the parties exchange signed balance updates off chain, and only the
opening and the final state are settled on chain. Apeiron implements payment
channels as native transactions.

**Post-quantum (PQ).** Cryptography believed to resist attack by a large
quantum computer, such as ML-DSA, ML-KEM and SLH-DSA; traditional
elliptic-curve and RSA schemes are not.

## R

**Receipt.** A per-transaction record of outcome (success or error, fee
charged); each Apeiron block header commits to a Merkle root over its receipts.

**RJC (Reactive JSON Contracts).** Apeiron's agent-authored contract format,
written as JSON with state, mutations, access rules and triggers, and executed
with gas metering.

**Rules version.** See *consensus rules version*.

## S

**Sabotage matrix.** Apeiron's check that a fix's tests have teeth: each guard
the fix added is removed or broken in turn, one row at a time, and a test must
fail for every row. A row that no test catches shows a gap in the tests.

**sCU.** The junior, first-loss tranche of the CU loss waterfall, which earns a
yield for absorbing defaults before holders do.

**Seed (master seed).** The single 32-byte secret from which both halves of an
Apeiron key pair are derived under separate domain strings; storing the seed is
enough to restore the key and its address.

**Self-test (key generation).** The check that a newly generated key signs
and verifies a probe message before it is returned; Apeiron key generation
fails closed if it does not.

**SLH-DSA.** The Stateless Hash-Based Digital Signature Algorithm of FIPS 205,
derived from SPHINCS+, whose security rests on hash functions only; signatures
are large (7,856 bytes for SLH-DSA-SHAKE-128s, 29,792 for SLH-DSA-SHAKE-256s).

**Spend guard.** Apeiron's single enforcement point for budget policies,
delegation caps and scoped authorisations, applied to what actually leaves an
account however the operation runs (signed, batched, delegated or scheduled).

**Sponsor.** An account that posts collateral or pays on behalf of another
and is repaid from that other party's earnings; for example, a sponsor can post
a worker's challenge-lane bond on Apeiron.

**State root.** A Merkle Patricia Trie root over the whole chain state (SHA3),
committed in each block header, so any node can prove or check any state item.

**Strict verification (verify_strict).** Ed25519 verification that refuses
non-canonical signature encodings, so each message has exactly one valid
signature per key; Apeiron uses it for the Ed25519 half of every hybrid
signature.

**Strong unforgeability (SUF-CMA).** A signature property under which an
attacker cannot produce any new valid signature, even a second one on a
message already signed; ML-DSA is designed to have it.

## T

**TEE (trusted execution environment).** Hardware-isolated execution with
signed attestation reports (for example AMD SEV-SNP, Intel TDX/SGX, NVIDIA
confidential computing); Apeiron uses attested device identities when GPU
workers underwrite capacity.

**Term locking.** Locking CU behind a redemption notice of 14, 30 or 90 days in
exchange for a share of the retainer fund's income; locked units still
transfer but cannot be redeemed until the notice has run.

## U

**Underwriting.** A GPU worker's standing obligation to deliver up to a
declared capacity, which requires an attested device identity and makes the
worker eligible for CU advances.

## V

**Validator.** A staked node that proposes and votes on blocks; Apeiron
requires at least 3 active validators and a minimum stake of 25,000 APER.

## W

**Watchdog (ML-DSA watchdog).** An Apeiron node component that re-verifies the
ML-DSA half of admitted and refused signatures with a second implementation
and records any disagreement with its exact bytes; by design it never changes
consensus.

**Worker (GPU worker).** A staked participant that attests its hardware,
claims and delivers inference jobs, and may underwrite capacity that backs CU.

## Symbols

**S ≤ m·ΣQ.** Apeiron's CU supply bound: units outstanding S may not exceed
the issuance margin m times the sum of workers' measured capacity ΣQ.

**[M], [S], [P], [I].** See *evidence labels*.
