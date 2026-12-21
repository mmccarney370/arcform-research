# Contributing

Thank you for helping. This repository is research, so the most valuable
contributions are the ones that test it: corrections, replications,
counter-examples, missing related work, and new case studies from other
projects that build payment or key infrastructure for agents.

By taking part you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
Security problems go through [SECURITY.md](SECURITY.md), never a public issue.

## Ways to contribute

| You want to | Do this |
|---|---|
| Report an error in a paper (a wrong number, a citation that does not say what we claim, a broken proof) | Open an issue with the **Correction** template. Quote the sentence and give the evidence. |
| Challenge a claim or a threat model | Open an issue with the **Research question** template. Counter-examples are especially welcome. |
| Replicate a result | Follow [methodology/reproducibility.md](methodology/reproducibility.md) and report what you got, matching or not, with the **Replication** template. Null and negative replications are as useful as positive ones. |
| Add a case study | Open an issue first describing the defect and confirming it is fixed and publicly disclosed, then send a pull request following [case-studies/README.md](case-studies/README.md). |
| Improve the `breakage-matrix` tool | Pull requests with tests. Run `python3 -m unittest discover -s tests -t .` in `tools/breakage-matrix/`. Standard library only. |
| Extend the incident dataset | Pull requests to `data/incidents/catalogue.csv` must follow [catalogue.schema.md](data/incidents/catalogue.schema.md), and `summarize.py` must still run. |

## Pull requests

1. Fork, branch from `main`, and keep each pull request to one change.
2. Text is GitHub-flavoured Markdown; diagrams are Mermaid; keep lines readable
   in a diff (wrap prose at about 80 to 100 characters where practical).
3. Every new factual claim carries an evidence label ([M], [S], [P], [I]; see
   [methodology/evidence-labels.md](methodology/evidence-labels.md)). Every
   external citation must have been read, not recalled, and is listed in the
   paper's `references.md` with URL and access date.
4. Code files start with `# SPDX-License-Identifier: Apache-2.0`.
5. CI must pass: it runs the tool's tests, regenerates the dataset tables, and
   checks internal links (`scripts/check_links.py`).
6. Sign off your commits (`git commit -s`) to certify the
   [Developer Certificate of Origin](https://developercertificate.org/).

By contributing you agree that your text and data are licensed under CC BY 4.0
and your code under Apache-2.0, as set out in [LICENSING.md](LICENSING.md).

## The standard a paper must meet

A paper is marked `draft` until it meets all of the following. Status moves
`draft` → `evaluated` (item 6 done) → `reviewed` (item 9 done).

1. **A research question that generalises** beyond one codebase, with the
   contributions stated as a numbered list.
2. **Related work from primary sources**, every citation read and recorded with
   URL and access date, and a table placing the mechanism against alternatives.
3. **Model and definitions**: system model, adversary model, and precise
   definitions of each property claimed. Economic mechanisms state strategy
   spaces and payoffs.
4. **Mechanism specification** precise enough to reimplement without reading the
   code.
5. **Analysis**: numbered propositions with proofs or stated bounds; explicit
   assumptions; say so where something cannot be proved.
6. **Evaluation designed before it is run**: hypotheses and refutation criteria
   stated in advance, baselines, justified workloads, at least five independent
   trials per configuration with dispersion, ablations, and negative results.
7. **Threats to validity and limitations**: internal, external and construct.
8. **Reproducibility appendix**: exact commit, commands, raw data under `data/`,
   and scripts that regenerate every table and figure.
9. **Adversarial review**: an independent reviewer, given only the paper and the
   code, tries to break the claims; findings and responses are appended.

## Disclosure rule for contributions

Do not submit details of a vulnerability that is not yet fixed, in Apeiron or
any other project. Describe only defects whose fixes have shipped and whose
owners have disclosed them, or report privately as SECURITY.md describes.
