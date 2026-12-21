# Apeiron incident catalogue

A coded dataset of **179 fixed defects** from the Apeiron agent-economy blockchain, recorded between 2026-11-27 and 2026-12-20. It is the data behind paper [AR-4](../../papers/AR-4-incident-taxonomy/paper.md) and the [case studies](../../case-studies/README.md).

| File | What it is |
|---|---|
| [`catalogue.csv`](catalogue.csv) | One row per incident: id, neutral title, date, component, defect class, severity (stated or inferred), whether it is agent-specific, how it was detected, the consensus-rules version of the fix, and whether the fix is guarded by a sabotage matrix. |
| [`catalogue.schema.md`](catalogue.schema.md) | Column definitions, the defect taxonomy (26 classes in 9 families), the severity rubric, the agent-specific criteria, detection categories and the exclusion policy. |
| [`summarize.py`](summarize.py) | Prints every table in AR-4 from the CSV. Python 3 standard library only. |

## Quick start

```sh
python3 summarize.py
python3 summarize.py --mermaid   # adds the Mermaid chart blocks
```

## Headline figures

Produced by `summarize.py` on this CSV [M]:

| Measure | Value |
|---|---|
| Incidents catalogued | 179 |
| Fixed by a consensus-rules change | 108 (60.3%) |
| Fix guarded by a sabotage matrix | 150 (83.8%) |
| Critical or high severity | 56 (31.3%) |
| Agent-specific | 34 (19.0%) |
| First detected by reading code (review, audit, design review, building nearby code) | 131 (73.2%) |
| First detected by a test (unit, integration, end-to-end, suite failure) | 27 (15.1%) |
| First detected by running the system | 21 (11.7%) |

## Where the data comes from

The Apeiron project writes one engineering report per defect or review finding: the problem, the evidence, the root cause, the fix, the tests, a sabotage matrix where one exists, and what remains. Each catalogue row was coded by one person from one report, using the scheme in `catalogue.schema.md`. Titles are rewritten; nothing is copied from the reports except identifiers, dates, stated severities and rules versions.

Source code references in AR-4 and the case studies are to commit `e6b37f6` (2026-12-20) of the Apeiron repository.

## What is not here

- **63 reports are withheld under the project's disclosure policy** (count only, as of release 1.3.0 and Apeiron main at `215ae47`, 2026-12-21). Only defects that are fixed, shipped at consensus-rules version 144 or earlier (or needing no rules change), and unrelated to any open item are catalogued. Consensus-rules version 145 is on Apeiron main but not yet activated on any network; the 19 reports written for it since release 1.0 are all withheld, and the 44 withheld at 1.0 were checked again against the open items at `215ae47` and remain withheld ([RN-1 §5](../../notes/RN-1-executable-review-findings-and-matrix-decay.md), [RN-2 §4](../../notes/RN-2-reviewer-tests-across-rounds-and-metered-determinism.md)).
- **14 reports are out of scope** because they record no defect (feature builds, a measurement, review documents, aggregate reports).
- The catalogue does **not** record which defects were introduced by an AI coding agent and which by people. The project does not keep that record.

## Known limitations

- Single coder, no inter-rater agreement measured.
- One primary class per incident; several reports describe more than one defect.
- 163 of 179 severities are inferred by the coder from a rubric; 16 are stated in the reports.
- `date` is the report date, so the data cannot measure how long a defect was present.

## Licence

CC BY 4.0. Cite as: Apeiron project, *Apeiron incident catalogue*, version 1.0, 2026-12-21.
