# Reproducibility

This file states how the numbers in this repository's papers can be reproduced, what each reproduction needs, and what cannot yet be reproduced by an outside reader. Each paper's own `README.md` carries the exact commands for that paper; this file sets the shared conventions.

## Three kinds of number

| Kind | Example | Needs | Reproducible today by an outside reader? |
|---|---|---|---|
| **Public artefact** | A result of a tool or script published in this repository, run on data in this repository | Only this repository and a standard toolchain | **Yes** |
| **Count or parse over the Apeiron code** | Number of sabotage rows at a commit | The Apeiron repository at the stated commit | **Not yet**: the repository is private |
| **Measurement of Apeiron running** | Block time at a given state size; test suite results | The Apeiron repository, its pinned toolchain, and hardware comparable to that described | **Not yet**: as above |

Every number in a paper names which kind it is, through its evidence label and source (see [evidence-labels.md](evidence-labels.md)).

## The Apeiron repository is private

The source code of Apeiron, the system these papers study, is in a private repository at the time of writing. The papers are written so that they can be read, checked for internal consistency and reused without it:

- every method is specified precisely enough to reimplement;
- every figure names the script, test, incident report and commit it comes from, so that it can be checked when the repository is opened;
- where a figure comes from a script, the script is published in the paper's `supporting/` folder when it runs on files alone (it can be read and judged even before it can be run);
- reference implementations of methods are published under [`tools/`](../tools/) with their own tests and examples, so that the method itself can be reproduced on other code today.

Files are cited as `path/to/file` at a commit of the Apeiron repository, for example commit `e6b37f6` (2026-12-20). When the repository is opened, those paths and commits are what to check out.

## Hardware

Measurements are reported with a generic description of the machine, the build profile and the statistic used. The machines used for the papers in this repository are of two kinds:

| Machine | Description |
|---|---|
| Development workstation | A 32-thread x86-64 laptop-class machine with 62 GB of RAM and a laptop-class NVIDIA GPU with 12 GB of memory |
| Test server | A multi-core x86-64 server used for full test suites and sabotage matrices; some measurements are pinned to 8 cores of it |

A measurement that depends on the machine (timing, memory) states which of these it used, whether the build was debug or release, how many runs were made and which statistic is reported (median, minimum of *n*). Counts and parses do not depend on the machine.

## Conventions every paper follows

1. **Exact commit.** Every figure about Apeiron names the commit it was taken at.
2. **Commands.** Each paper's README lists the commands that regenerate its tables, in the order to run them, with the expected output.
3. **Scripts, not hand edits.** Tables are produced by scripts where possible. A table assembled by hand from reports (for example, a catalogue of incidents) says so and names each report.
4. **Read-only analysis.** Analysis scripts that read the Apeiron code do not modify it and do not run its code; where a script must evaluate part of a file (for example, to resolve a file-name constant), it says so.
5. **Raw data.** Where a paper reports measurements, the raw data is committed under [`data/`](../data/) with the script that produced it.
6. **Null results.** A quantity that was not measured is reported as not measured.
7. **Toolchains.** A paper that needs a compiler or runtime names the version. The Apeiron repository pins its Rust toolchain in `rust-toolchain.toml`.

## Per-paper status

| Paper | Public artefacts reproducible now | Needs the Apeiron repository |
|---|---|---|
| [AR-2: Breakage testing](../papers/AR-2-breakage-testing/README.md) | The reference tool's 35 unit tests and the toy example's matrix (2 of 3 caught, 1 missed) in [`tools/breakage-matrix/`](../tools/breakage-matrix/README.md) | Tables 2 and 3 (`supporting/inventory.py` on commit `e6b37f6`), the anchor count, and the incident-derived tables |

Other papers add their row here when they are published.

## Reproducing AR-2

Public part:

```sh
cd tools/breakage-matrix
python -m unittest discover -s tests -t .
python -m breakage_matrix run examples/toy-ledger/manifest.toml --md matrix.md --json matrix.json
```

Expected: `Ran 35 tests ... OK`; then `GAPS: 1 missed; 2 of 3 caught` and exit status 1. Python 3.9 or later; TOML manifests need 3.11 or later.

With the Apeiron repository at commit `e6b37f6`:

```sh
python3 papers/AR-2-breakage-testing/supporting/inventory.py /path/to/apeiron-network
python3 /path/to/apeiron-network/scripts/ci/check_sabotage_anchors.py
```

Expected: 119 scripts, 1,390 rows, 187 labelled "as before"; and `1399 sabotage rows checked, 0 stale`.

Running Apeiron's sabotage matrices themselves needs the repository's pinned Rust toolchain, a shared Cargo build directory, and for the SDK scripts the TypeScript and Python SDKs built as the scripts' headers describe. Each row costs one incremental rebuild of the sabotaged crate and one named test; the project has not recorded total run time.
