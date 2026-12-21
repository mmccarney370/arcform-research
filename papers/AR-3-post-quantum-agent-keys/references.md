# AR-3 references

All external sources below were fetched and checked against the claim they
support on **2026-12-21**. Each entry gives the title, the author or
organisation, the URL, and what the note takes from it. Sources that could not
be verified were dropped, and the one partial verification is marked.

## Standards and guidance

1. **FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard.**
   National Institute of Standards and Technology, 13 August 2024.
   <https://csrc.nist.gov/pubs/fips/203/final>. Accessed 2026-12-21.
   Used for: ML-KEM and its three parameter sets (§3, §4.6).

2. **FIPS 204, Module-Lattice-Based Digital Signature Standard.** National
   Institute of Standards and Technology, 13 August 2024.
   <https://csrc.nist.gov/pubs/fips/204/final>; full text
   <https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf>. Accessed
   2026-12-21. Used for: parameter sets, categories and sizes (Tables 1 and 2);
   SUF-CMA design goal (§3.1); hedged and deterministic signing; context string
   of at most 255 bytes, empty by default (§5.2).

3. **FIPS 205, Stateless Hash-Based Digital Signature Standard.** National
   Institute of Standards and Technology, 13 August 2024.
   <https://csrc.nist.gov/pubs/fips/205/final>; full text
   <https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.205.pdf>. Accessed
   2026-12-21. Used for: SLH-DSA, derived from SPHINCS+; Table 2 sizes for
   SLH-DSA-SHAKE-128s and SLH-DSA-SHAKE-256s.

4. **Post-Quantum Cryptography: FIPS 203, 204 and 205 standards page.** NIST
   Computer Security Resource Center.
   <https://csrc.nist.gov/Projects/post-quantum-cryptography/pqc-standards>.
   Accessed 2026-12-21. Used for: the statement that a FIPS for a
   FALCON-derived signature is in development.

5. **NIST IR 8547, Transition to Post-Quantum Cryptography Standards.** D.
   Moody, R. Perlner, A. Regenscheid, A. Robinson, D. Cooper. National Institute
   of Standards and Technology, October 2026.
   <https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf>; announcement
   <https://csrc.nist.gov/news/2026/transition-to-pqc-standards-nist-ir-8547>.
   Accessed 2026-12-21. Used for: security categories (Table 1); ECDSA, EdDSA
   and RSA deprecated after 2030 and disallowed after 2035 (Table 2); dual
   signatures acceptable when all components verify and at least one is
   approved (§3.2.2).

6. **RFC 9794, Terminology for Post-Quantum Traditional Hybrid Schemes.** F.
   Driscoll, M. Parsons, B. Hale. IETF, Informational, June 2025.
   <https://www.rfc-editor.org/info/rfc9794>. Accessed 2026-12-21. Used for: the
   definition of a PQ/T hybrid digital signature.

7. **RFC 9955, Hybrid Signature Spectrums** (formerly
   draft-ietf-pquip-hybrid-signature-spectrums). N. Bindel, B. Hale, D.
   Connolly, F. Driscoll. IETF, Informational, July 2026.
   <https://datatracker.ietf.org/doc/draft-ietf-pquip-hybrid-signature-spectrums/>.
   Accessed 2026-12-21. Used for: weak and strong non-separability and
   simultaneous verification.

8. **RFC 10073, Composite Module-Lattice-Based Digital Signature Algorithm
   (ML-DSA) for Use in X.509 Public Key Infrastructure** (formerly
   draft-ietf-lamps-pq-composite-sigs). M. Ounsworth, J. Gray, M. Pala, J.
   Klaußner, S. Fluhrer. IETF, Standards Track, November 2026.
   <https://datatracker.ietf.org/doc/draft-ietf-lamps-pq-composite-sigs/>.
   Accessed 2026-12-21. Used for: all-components-must-verify rule; Ed25519
   paired with ML-DSA-44 and ML-DSA-65; WNS for both components and limited SNS
   for the ML-DSA component.

## Cryptanalysis and implementation security

9. **Initial Assessment of Anthropic's Findings on Lattice Cryptography.**
   Cryptography Incident Review Group (CIRG), 30 November 2026.
   <https://cirg.org/statements/1/>. Accessed 2026-12-21. Used for: the
   assessment that the reported attack falls far short of compromising the
   current NIST standards; the recommendations on security level, hybrids
   across mathematical families and agility.

10. **Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities:
    Resource Estimates and Mitigations.** R. Babbush, A. Zalcman, C. Gidney, M.
    Broughton, T. Khattar, H. Neven, T. Bergamaschi, J. Drake, D. Boneh.
    Cryptology ePrint Archive 2026/625 (revised 15 April 2026).
    <https://eprint.iacr.org/2026/625>. Accessed 2026-12-21. Used for: logical
    qubit, Toffoli and physical qubit estimates for 256-bit ECDLP on secp256k1.

11. **How to factor 2048 bit RSA integers with less than a million noisy
    qubits.** C. Gidney. arXiv:2505.15917, May 2025.
    <https://arxiv.org/abs/2505.15917>. Accessed 2026-12-21. Used for: the
    RSA-2048 estimate.

12. **A Single Trace Fault Injection Attack on Hedged CRYSTALS-Dilithium.** S.
    Jendral. Cryptology ePrint Archive 2024/238 (also FDTC 2024).
    <https://eprint.iacr.org/2024/238>. Accessed 2026-12-21. Used for: key
    recovery from one fault-injected signature with probability 0.582 on an
    ARM Cortex-M4.

13. **libcrux-ml-dsa, crate README (version 0.0.7).** Cryspen.
    <https://docs.rs/crate/libcrux-ml-dsa/0.0.7>. Accessed 2026-12-21. Used for:
    the statement that field arithmetic, NTT polynomial arithmetic and
    serialization in the portable and AVX2 paths are formally verified with hax
    and F*. *Partial verification:* the README read is for version 0.0.7;
    Apeiron uses 0.0.12, whose README was not checked.

14. **Towards Post-Quantum Blockchain Migration: Benchmarking ML-DSA, FN-DSA,
    and SLH-DSA in Polkadot Substrate.** R. Singh, H. Tewari. arXiv:2612.13109,
    December 2026. <https://arxiv.org/abs/2612.13109>. Accessed 2026-12-21.
    Used for: the abstract's conclusions only. Its size and timing figures were
    not verified and are not used.

## Other chains

15. **Ethereum post-quantum transition.** pq.ethereum.org (page last
    updated 19 December 2026). <https://pq.ethereum.org/transition/>. Accessed
    2026-12-21. Used for: programmable account authentication (EIP-8141),
    hash-based validator signatures (leanXMSS) aggregated by leanVM, and the
    provisional Hegotá timing.

16. **Making Sui Quantum-Ready.** Sui, 6 August 2026 (updated 3 December 2026).
    <https://www.sui.io/blog/making-sui-quantum-ready>. Accessed 2026-12-21.
    Used for: ML-DSA-65 native accounts, SLH-DSA-SHA2-128s vaults in Move, and
    the stated timeline.

17. **Algorand targets broad quantum resilience by 2027.** Algorand, 18 June
    2026 (updated 4 September 2026).
    <https://algorand.co/blog/algorand-targets-broad-quantum-resilience-by-2027>.
    Accessed 2026-12-21. Used for: Falcon state proofs, Falcon LogicSignature
    and native Falcon-1024 accounts, and planned hybrid accounts.

18. **QRL roadmap.** QRL (theqrl.org). <https://www.theqrl.org/roadmap>.
    Accessed 2026-12-21. Used for: ML-DSA-87 for accounts and validators on the
    QRL 2.0 testnet; planned SLH-DSA integration.

19. **BIP-360: Pay-to-Merkle-Root (P2MR).** H. Beast, E. Heilman, I. Foxen
    Duke. Bitcoin Improvement Proposal, draft.
    <https://raw.githubusercontent.com/bitcoin/bips/master/bip-0360.mediawiki>.
    Accessed 2026-12-21. Used for: the proposed output type without a key path
    and the absence of post-quantum signatures in the proposal.

## Apeiron sources (internal; commit `e6b37f6` of the Apeiron repository)

The Apeiron repository is not public at the time of writing. The note restates
every figure it takes from these sources.

| Source | Content used |
|---|---|
| `crates/apeiron-crypto/src/hybrid.rs` | Key derivation, signing, strict verification, algorithm tag, tests |
| `crates/apeiron-crypto/src/at_rest.rs`, `keystore.rs` | Sealing and keystore formats |
| `crates/apeiron-crypto/src/mldsa_watchdog.rs`, `crates/apeiron-node/src/mldsa_watchdog.rs` | Second-opinion verification and the node watchdog |
| `crates/apeiron-crypto/tests/mldsa_differential.rs`, `mldsa_backend_compat.rs`, `fips204_upgrade.rs` | Differential and regression tests |
| `crates/apeiron-crypto/examples/verify_cost.rs` | Verification benchmark |
| `crates/apeiron-core/src/transaction.rs` | Signed bytes of a transaction |
| `crates/apeiron-consensus/src/lib.rs`, `engine.rs`, `tests/pq0e_no_bls_in_finality.rs` | Hybrid-signed consensus messages; the BLS guard |
| `crates/apeiron-runtime/src/state.rs`, `crates/apeiron-node/src/sequencer.rs` | Permanent addresses (`key_bindings`); rules version and consensus-parameters fingerprint |
| `WHITEPAPER.md` §3, §5, §6 | Cryptography, consensus and measured throughput summaries |
| Engineering reports PQ-0A, PQ-0B, PQ-0E, PQ-0F, PQ-0g, C5, BLS-REMOVE, KS-DELIVERY, KS-REFUSE | Problems, fixes, tests and sabotage results |
| Engineering reports FEE-COV, FEE-WORST, FEE-SIZE, PG-MULTIHOST | Measured verification cost, transaction size and throughput |
