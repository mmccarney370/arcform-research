# AR-2: Breakage Testing

**Proving That Each Fix Is Guarded, with Sabotage Matrices for Consensus Code**

| | |
|---|---|
| **Paper** | [paper.md](paper.md) |
| **References** | [references.md](references.md) (what was checked in each source) |
| **Version** | 1.0, 2026-12-21 |
| **Status** | `draft`: experience report with measurements; independent adversarial review not yet done |
| **Licence** | Text CC BY 4.0; code (the reference tool and `supporting/`) Apache-2.0 |
| **Reference tool** | [`tools/breakage-matrix/`](../../tools/breakage-matrix/README.md) |

## Summary

A regression test that fails on the unfixed code shows that a defect existed, not that the test depends on each part of the fix. Breakage testing closes that gap: for every fix, the fixer writes *sabotages* that put the old defect (and plausible variants) back, one at a time; a script checks that a named test fails for each, and the resulting *sabotage matrix* is part of the fix's definition of done.

The paper:

- defines the method (sabotage, row, matrix, caught/missed/errored, control rows) and states four elementary propositions, each tied to an error the project made;
- relates it to mutation testing (PIT, mutmut, cargo-mutants, Stryker), fault injection, N-version and differential testing, and regression testing;
- reports its use in the Apeiron project: 119 scripts and 1,390 rows at commit `e6b37f6`; first-run survivors grouped into eight causes (masking by an earlier guard and unreached paths dominate); the matrix harness's own defects; recorded equivalent and redundant rows; and a null result on cost;
- discusses the method as a check on code written by an AI coding agent and read by an independent reviewer.

## Key figures

| Figure | Value | Source |
|---|---|---|
| Sabotage scripts / rows | 119 / 1,390 | `supporting/inventory.py` on `e6b37f6` |
| Anchors checked, stale | 1,399, 0 | `scripts/ci/check_sabotage_anchors.py` on `e6b37f6` |
| Rows that reproduce the original defect exactly ("as before") | 187 (13%) | `supporting/inventory.py` |
| Incident reports mentioning a matrix | 177 of 237 | text search of `docs/research/incidents/` |
| First-run survival, where reported | about 1–7% of rows | incident reports and review records (§5.3) |
| Rows that had silently stopped applying before the anchor check existed | 25 of 363 | incident CI-1 |
| Matrix run time | **not measured** by the project | §5.7 |

## Reproducing the figures

**Without the Apeiron repository** (public material only):

```sh
cd tools/breakage-matrix
python -m unittest discover -s tests -t .          # expect: Ran 35 tests ... OK
python -m breakage_matrix run examples/toy-ledger/manifest.toml
# expect: GAPS: 1 missed; 2 of 3 caught   (exit status 1)
```

**With the Apeiron repository** at commit `e6b37f6` (private at the time of writing; see [methodology/reproducibility.md](../../methodology/reproducibility.md)):

```sh
python3 supporting/inventory.py /path/to/apeiron-network          # Tables 2 and 3, safeguard counts
python3 /path/to/apeiron-network/scripts/ci/check_sabotage_anchors.py
# expect: 1399 sabotage rows checked, 0 stale
```

`inventory.py` reads the scripts without running them. Running the matrices themselves needs the Rust toolchain pinned by the repository, a shared build directory, and, for some scripts, the SDKs built; budget for one incremental crate rebuild plus one named test per row.

Tables 4–6 are drawn from the incident reports named in each row (in `docs/research/incidents/` of the Apeiron repository) and, for process facts only, from the project's internal review records, which are not published.

## Files

| File | Contents |
|---|---|
| `paper.md` | The paper |
| `references.md` | External and project sources, with what was verified in each |
| `supporting/inventory.py` | Read-only parser that regenerates Tables 2 and 3 from an Apeiron checkout |

## Disclosure note

One batch of findings, a consensus-rules version whose follow-up work has not landed, is withheld from this paper; its sabotage script is counted only in aggregate figures.
