# Evidence labels

Every claim in this repository's papers carries a label saying what kind of evidence it rests on. The labels come from the Apeiron project's research and incident records, where they have been used since November 2026. This file defines them and gives the rules for applying them.

There are two families:

- **Evidence labels** ([M], [S], [P], [I]) say *where a claim comes from*. Every factual claim in a paper has one.
- **Verification labels** ([V], [V-partial], [U], [C]) say *what has been done to check a claim someone else made*, typically a finding in a review. They are used when triaging findings, not when stating our own results.

## Evidence labels

| Label | Name | Meaning | What must accompany it |
|---|---|---|---|
| **[M]** | Measured | Produced in this project by code, a test, a harness, a script or a count over the project's own files. Repeatable. | The test, script, report or commit it comes from, so that the measurement can be repeated. For performance figures: build profile, a generic hardware description, number of runs and the statistic (median, minimum). |
| **[S]** | Source | Taken from an external source that the author fetched and read. | A numbered reference with authors or organisation, title, URL and access date. The reference list says what was checked in the source (the abstract only, a record only, the full text). |
| **[P]** | Proved | Follows from stated definitions and assumptions by an argument given in the paper. | The proposition, its assumptions, and the proof or proof sketch. |
| **[I]** | Inference | The author's reasoning from [M], [S] and [P] claims, not independently checked. | Enough of the reasoning for the reader to disagree with it. |

### Rules

1. **One label per claim, the weakest that applies.** A claim that combines a measurement with an inference is [I]. A number computed from a measured number by stated arithmetic stays [M] if the arithmetic is shown.
2. **A number names its source.** "1,390 rows [M: `supporting/inventory.py` on commit `e6b37f6`]", not "about 1,400 rows [M]".
3. **[S] means read, not recalled.** A citation the author has not fetched and read is not used. Where only a bibliographic record or a secondary source was read, the reference list says so, and the claim relies only on what that record supports.
4. **Negative and null results are labelled too.** "Not measured" is a finding; it is stated, not omitted.
5. **[M] for internal records.** A fact taken from the project's own incident reports or review records is [M] when the record reports a measurement or a count, and the record is named. Internal review records that are not published are cited only for facts about process.
6. **No label upgrades by repetition.** A claim does not become [M] because a later document repeats it. Trace it to the measurement.

### A note on [P]

In the project's early combined research record (November 2026), [P] meant *policy*: a constant chosen by decision, not derived. From the project's paper standard onward, and in every document in this repository, [P] means *proved*. A constant chosen by decision is stated as such in words ("a policy choice"), and the reason for the choice is given.

## Verification labels

Used when a review, an audit or an external report makes claims about the code, and the project records how far each claim has been checked.

| Label | Meaning |
|---|---|
| **[V]** | Verified by reading the cited code (or by running a test, which is then named). |
| **[V-partial]** | Some parts of the finding verified; the record says which. |
| **[U]** | Not yet verified. The finding stands as reported but is not relied on. |
| **[C]** | Contradicted or outdated, with the evidence. |

### Rules

1. **Every finding starts as [U].** A reviewer's confidence does not change the label; only a check does.
2. **[V] names what was read.** File and line ranges at a stated commit, or the test that reproduces the finding.
3. **[C] needs evidence,** for example the code that already prevents the reported behaviour, or a test that shows the reported behaviour does not occur.
4. **A [V] finding becomes work.** In the project, each verified finding becomes an incident report with its own failing test, fix and sabotage matrix (see [review-protocol.md](review-protocol.md)).

## Examples

> The anchor check reports 1,399 edits checked and 0 stale **[M: `scripts/ci/check_sabotage_anchors.py`, commit `e6b37f6`, run 2026-12-21]**.

> Just et al. report a statistically significant correlation between mutant detection and real-fault detection, independent of coverage **[S: 4]**.

> If a fix adds two guards in series and the test's input is refused by the first, removing the second leaves the test passing **[P: AR-2, Proposition 2]**.

> Diff-scoped matrices should cost less than whole-code mutation for the same fix **[I]**.

> A reviewer reports that a handler never checks that the signer owns the key it registers: **[U]** when received; **[V]** once the cited lines have been read at a stated commit and the behaviour confirmed; **[C]** if the check is found elsewhere on every path, with those lines named.
