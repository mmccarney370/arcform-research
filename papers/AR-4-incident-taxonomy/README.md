# AR-4: Defects in an Agent-Economy Blockchain

**An empirical taxonomy of 179 fixed incidents from the Apeiron project.**

| Field | Value |
|---|---|
| ID | AR-4 |
| Version | 1.0 (2026-12-21) |
| Status | Published research note; single-coder study |
| Licence | CC BY 4.0 |
| Length | about 7,000 words, 8 tables, 3 charts |

## Files

| File | Contents |
|---|---|
| [`paper.md`](paper.md) | The paper: research questions, method, results, lessons for builders, related work, limitations, threats to validity. |
| [`references.md`](references.md) | External sources with what was verified on 2026-12-21, and the Apeiron sources used. |

## Data and reproduction

The paper's tables and charts are produced from the catalogue:

```sh
cd ../../data/incidents
python3 summarize.py --mermaid
```

- Dataset: [`data/incidents/catalogue.csv`](../../data/incidents/catalogue.csv)
- Coding scheme: [`data/incidents/catalogue.schema.md`](../../data/incidents/catalogue.schema.md)
- Worked examples: [`case-studies/`](../../case-studies/README.md)

## Key findings

1. Verification failures (`VERIFY`) are the largest defect class: 19 of 179 incidents, 11 of them critical or high. The usual shape is a check present on one path and missing on another.
2. 34 incidents (19.0%) matter specifically because users are agents. They cluster in observability (8 of 11 `OBSERVE`), persistence across restarts and retries (5 of 6 `PERSIST`) and consent over keys and funds (2 of 2 `CONSENT`), and are more often critical or high (44%) than the rest (28%).
3. Reading code found 73.2% of incidents and 82% of the critical or high ones; tests found 15.1%; running the system found 11.7%.
4. No incident was first found by a sabotage matrix, but 150 fixes (83.8%) are guarded by one, and sabotage runs repeatedly exposed tests that no longer tested their bug.
5. Two of the seven critical incidents are the same pattern: a security rule enforced in one execution engine and not in the other.

## Scope and disclosure

The catalogue includes only defects that are fixed, shipped at consensus-rules version 144 or earlier (or needing no rules change), and unrelated to items the project still lists as open. 44 reports were withheld under that policy (count only). The project does not record which defects were introduced by an AI coding agent, and the paper makes no claim about it.

## Cite as

Apeiron project. *Defects in an Agent-Economy Blockchain: An Empirical Taxonomy of 179 Fixed Incidents.* AR-4, version 1.0, 2026-12-21. CC BY 4.0.
