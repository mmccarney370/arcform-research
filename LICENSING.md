# Licensing

This repository holds two kinds of work, and each has the licence that suits it.

| What | Where | Licence | File |
|---|---|---|---|
| Text, figures, diagrams and data: papers, case studies, methodology, docs, `catalogue.csv`, the RP-1 PDF and LaTeX source | `papers/`, `case-studies/`, `methodology/`, `docs/`, `data/**/*.csv`, `data/**/*.md`, all other `.md` files | Creative Commons Attribution 4.0 International (CC BY 4.0) | [LICENSE-CC-BY-4.0](LICENSE-CC-BY-4.0) |
| Code: the breakage-matrix tool, analysis scripts, CI and helper scripts | `tools/`, `scripts/`, `data/**/*.py`, `papers/*/supporting/*.py`, `.github/` | Apache License 2.0 | [LICENSE](LICENSE) |

Code files carry an `SPDX-License-Identifier: Apache-2.0` line.

## Why these two

- **CC BY 4.0 for research text and data.** It is the licence most research
  funders and open-access venues ask for. Anyone may copy, translate, adapt and
  build on the work, commercially or not, provided they give credit. Software
  licences fit prose and datasets poorly; CC licences are written for them.
- **Apache-2.0 for code.** It is permissive like MIT, so the tool can be used in
  any project, and it adds an explicit patent licence and patent-retaliation
  clause, which matters for testing and cryptography tooling that companies may
  adopt. The Apeiron implementation is dual-licensed MIT OR Apache-2.0, so
  Apache-2.0 code here is compatible with it.
- Creative Commons itself recommends against CC licences for software, which is
  why the code is not CC BY.

## Attribution

Please credit "Arcform LLC" and link to this repository or to the paper you use.
[CITATION.cff](CITATION.cff) and each paper's README give ready-made citations.

## Third-party material

The Code of Conduct is adapted from the Contributor Covenant 2.1 (CC BY 4.0).
Quotations from external sources are short, attributed, and used under fair use
or the source's own licence; all external sources are listed in each paper's
`references.md`.
