# AR-4 references

All external sources were fetched and checked on **2026-12-21**. Each entry records what was verified. Sources that could not be verified were not cited.

## External sources [S]

| # | Reference | URL | Verified content used in AR-4 |
|---|---|---|---|
| 1 | Zhiyuan Wan, David Lo, Xin Xia, Liang Cai. "Bug Characteristics in Blockchain Systems: A Large-Scale Empirical Study." 14th International Conference on Mining Software Repositories (MSR 2017), Buenos Aires. DOI 10.1109/MSR.2017.59. | https://ink.library.smu.edu.sg/sis_research/3695 | 1,108 bug reports from eight open-source blockchain systems; ten categories; semantic bugs most common; security bugs have the longest median fix time. |
| 2 | Xiao Yi, Daoyuan Wu, Lingxiao Jiang, Yuzhou Fang, Kehuan Zhang, Wei Zhang. "An Empirical Study of Blockchain System Vulnerabilities: Modules, Types, and Patterns." ESEC/FSE 2022, Singapore. DOI 10.1145/3540250.3549105. | https://arxiv.org/abs/2110.12162v2 ; venue confirmed at https://2022.esec-fse.org/details/fse-2022-research-papers/27/An-Empirical-Study-of-Blockchain-System-Vulnerabilities-Modules-Types-and-Patterns | 1,037 vulnerabilities and 2,317 patches in Bitcoin, Ethereum, Monero and Stellar; consensus, wallet and networking modules each over 200 issues; about 70% traditional types; 21 blockchain-specific patterns. |
| 3 | Youngseok Yang, Taesoo Kim, Byung-Gon Chun. "Finding Consensus Bugs in Ethereum via Multi-transaction Differential Fuzzing." 15th USENIX Symposium on Operating Systems Design and Implementation (OSDI '21), pp. 349–365. | https://www.usenix.org/conference/osdi21/presentation/yang | Fluffy, a multi-transaction differential fuzzer; two new consensus bugs in Geth; one later triggered on mainnet, splitting nodes running a stale version. |
| 4 | Zhuo Zhang, Brian Zhang, Wen Xu, Zhiqiang Lin. "Demystifying Exploitable Bugs in Smart Contracts." ICSE 2023 Technical Track, Melbourne. | https://conf.researchr.org/details/icse-2023/icse-2023-technical-track/179/Demystifying-Exploitable-Bugs-in-Smart-Contracts | 516 real-world exploitable smart-contract vulnerabilities (2021–2022); tool-undetectable bugs grouped into seven types; 15 critical zero-day bugs reported. |
| 5 | Yue Jia, Mark Harman. "An Analysis and Survey of the Development of Mutation Testing." IEEE Transactions on Software Engineering 37(5):649–678, September 2011. | https://bibbase.org/network/publication/jia-harman-ananalysisandsurveyofthedevelopmentofmutationtesting-2011 | Bibliographic record (journal, volume, issue, pages, year). Used as the general reference for mutation testing as a measure of test-suite quality. |
| 6 | Luka Isailovic et al. "ERC-7715: Request Permissions from Wallets." Ethereum Improvement Proposals, Standards Track (ERC), status Draft, created 2024-05-24. | https://eips.ethereum.org/EIPS/eip-7715 | A JSON-RPC method for a dapp to request permission from a wallet to execute transactions on a user's behalf; typed permissions; optional rules such as expiry. |
| 7 | Stripe. "Idempotent requests." Stripe API reference. | https://docs.stripe.com/api/idempotent_requests | The first result for an idempotency key is saved and returned to retries; a retry with different parameters is refused with an error; v1 keys are removed after at least 24 hours. |
| 8 | The Rust Project. `std::collections::HashMap`, Rust standard library documentation. | https://doc.rust-lang.org/std/collections/struct.HashMap.html | The default hasher is randomly seeded per instance; iteration order is arbitrary. |
| 9 | The Rust Project. Clippy lint `arithmetic_side_effects`, source file. | https://rust.googlesource.com/rust-clippy/+/refs/heads/stable/clippy_lints/src/operators/arithmetic_side_effects.rs | Reports arithmetic operations that can have unexpected side effects (such as overflow panics); covers binary operators, compound assignment, negation and some integer methods. |

## Apeiron sources [M]

Apeiron's engineering incident reports are project-internal and are cited by identifier. Code is cited by path at commit `e6b37f6` (2026-12-20) of the Apeiron repository, which is the `main` branch at the time of writing.

| Source | Used for |
|---|---|
| The 237 reports in the project's incident directory at `e6b37f6` | Corpus (Section 4.1). 179 coded in [`catalogue.csv`](../../data/incidents/catalogue.csv). |
| `docs/research/archive/machine-economy-research-2026-11.md` | Origin and definition of the sabotage-matrix method (Section 2.2). |
| `README.md` | System description (Section 2.1). |
| `scripts/sabotage/` (120 scripts at `e6b37f6`) | Format of a sabotage matrix: each row replaces one guard in a source file, runs a named test, and requires it to fail. |
| Reports cited by identifier in the text | BLOCK-SIG, C1, AUD-ECHO, STM-MSG, CHAN-COMPUTE, CHAN-TOPUP, SPAWN-CONSENT, SPAWN-LIVE, SPAWN-KEY, PARAM-AUTH, GOV-APPLY, OVF-2, SLA-OVF, FAIL-JOURNAL, RB-1, MOD-1, VAL-REFUSED, BUDGET-TOTAL, MCP-SPEND-SAFETY, MCP-KEYLESS, GW-END-FUNDS, GW-END-HOLDINGS, D-8, D-12, H1, RCPT-CHECK, EXEC-COPY, PG-STM-PUBLISH, SDK-WAIT, DEC-2, PQ-0A, TEST-APPLIED, TEST-FAILXFER, TEST-FUZZ-BIAS, CI-1, WRK-E2E. |

## Evidence labels

[M] measured in the Apeiron project (named test, script, report or commit) · [S] external source read and verified · [P] proved · [I] inference.
