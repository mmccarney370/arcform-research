# Governance: how this repository grows

This is a living repository. It is the public record of an active research and
engineering programme, and it changes on a schedule and by stated rules. This
file sets out those rules so that readers can trust what they find here and
know what to expect next.

## Who decides

| Role | Who | Responsibility |
|---|---|---|
| **Maintainer** | Arcform LLC | Sets the research agenda, approves releases, decides what may be disclosed, answers correspondence |
| **Contributors** | Anyone | Corrections, replications, counter-examples, case studies, tool and dataset improvements, through issues and pull requests ([CONTRIBUTING.md](CONTRIBUTING.md)) |
| **Reviewers** | Independent readers, human or AI, given the paper and the evidence but not our conclusions | Try to break a paper's claims before it is marked `reviewed`; their findings and our responses are appended to the paper |

Decisions are made in the open on GitHub issues and pull requests, except
security reports, which follow [SECURITY.md](SECURITY.md).

## How material enters

```mermaid
flowchart LR
    A["Finding in Apeiron work<br/>(review, test, live run)"] --> B["Engineering incident report<br/>(private, with the fix)"]
    B --> C{"Fix on Apeiron main<br/>and no related open item?"}
    C -- "no" --> D["Withheld;<br/>count published"]
    D --> C
    C -- "yes" --> E["Catalogue row<br/>(data/incidents)"]
    E --> F{"Instructive for<br/>other builders?"}
    F -- "yes" --> G["Case study"]
    F -- "pattern across many" --> H["Paper section or new paper"]
    A --> N["Research note on the review round<br/>(counts only for open items)"]
    N --> I
    G --> I["Release"]
    H --> I
    E --> I
```

1. **Every defect gets an engineering report** in the Apeiron project, with the
   evidence, root cause, fix, tests and sabotage matrix.
2. **Disclosure gate.** A finding is published here only after its fix is on the
   Apeiron main branch and nothing related to it is still open. Until then only
   the number of withheld findings is reported.
3. **Catalogue.** Each disclosed defect becomes a row in
   [`data/incidents/catalogue.csv`](data/incidents/catalogue.csv), coded by the
   scheme in [`catalogue.schema.md`](data/incidents/catalogue.schema.md).
4. **Case studies** are written for defects whose lesson transfers to other
   projects building keys, wallets, spend limits or payment rails for agents.
5. **Research notes** record what each reviewed build step showed about method,
   measurement or design ([notes/](notes/README.md)). They follow the same gate:
   an open item appears only as a count.
6. **Papers** come from questions that generalise beyond one codebase and meet the
   [paper standard](CONTRIBUTING.md#the-standard-a-paper-must-meet).

## Versioning

| What | Scheme | Example |
|---|---|---|
| The repository | [Semantic Versioning](https://semver.org/): minor for new papers, research notes, case studies or dataset rows; patch for corrections; major for a change in structure or licence | 1.2.0 |
| Each paper | Its own version in its front matter; minor for new sections or results, patch for errata | AR-2 v1.0 |
| Paper status | `draft` → `evaluated` (evaluation section complete) → `reviewed` (independent adversarial review appended) | AR-4 `preprint` |
| The dataset | Versioned with the repository; every row records the Apeiron consensus-rules version of its fix | catalogue at 1.1.0 |

## Corrections and errata

- A factual error is fixed with a version bump and an **Errata** entry at the end
  of the paper, stating what changed and why. Earlier versions stay in the git
  history, and tagged releases are never rewritten.
- A result that fails to replicate is reported in the paper, not removed.
- Superseded material moves to an archive section, marked superseded, so that
  citations keep resolving.

## Release cadence

| Cadence | What ships |
|---|---|
| **Monthly minor release** | The research notes and any newly disclosable dataset rows from that month's reviewed build steps, with a [CHANGELOG](CHANGELOG.md) entry and a tag |
| **Quarterly minor release** | New papers or paper versions, case studies, dataset rows and tool versions, each listed in [CHANGELOG.md](CHANGELOG.md) and tagged |
| **Patch releases as needed** | Corrections and errata |
| **Continuously** | Issues, discussion and the [research agenda](RESEARCH_AGENDA.md) |

Each release is tagged `vX.Y.Z` with release notes. Planned contents and target
dates are in [ROADMAP.md](ROADMAP.md).

## What stays out

- Details of any vulnerability whose fix has not landed, in Apeiron or elsewhere.
- Secrets, infrastructure details and personal data.
- Claims without evidence: every claim carries an evidence label
  ([methodology/evidence-labels.md](methodology/evidence-labels.md)).
- Any suggestion of endorsement by a company or institution that has not given it.
