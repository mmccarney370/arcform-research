# Review protocol: AI-written build steps under independent review

This file describes how the Apeiron project builds and checks its code, as recorded in its build briefs, work list, incident reports and review records. It describes practice as those sources show it, including where practice changed after something went wrong. It is not a recommendation for every project, though [AR-2](../papers/AR-2-breakage-testing/paper.md) §7 discusses what generalises.

## Roles

| Role | Who | Does | Does not |
|---|---|---|---|
| **Owner** | The project's human owner | Sets direction; approves briefs before they are sent; answers the scope and policy questions a brief lists; under the brief studied, approved every consensus rule before it reached the main branch | Write the code |
| **Builder** | An AI coding agent working in the repository | Writes the code, tests, sabotage scripts and incident reports for each step; runs the suites; reports back with a check-in | Merge its own work to `main` without a clean suite and a review |
| **Reviewer** | A separate AI agent session with read-only access to the repository | Reads the actual diff against the brief, the acceptance criteria and the project thesis; may dispatch parallel sub-reviewers by area; since 2026-12-21, may write new failing tests in its own copy as executable findings; returns a verdict with numbered findings | Change the builder's code or existing tests; approve from the builder's report alone |

Earlier in the project, an independent AI session also performed a whole-codebase static review, reading code without building or running it; its findings were triaged one by one with verification labels (see [evidence-labels.md](evidence-labels.md)) [project incident record REVIEW-2026-11-27].

## The thesis that reviews check against

The build brief states the project's thesis: agents will soon be the main users of financial rails, and an agent will choose a chain only if (1) **it can do everything itself**: it creates its own key, gets started, earns, pays, buys compute and checks the result, with no person or operator holding its key or approving a step; and (2) **it can trust what it is using**: the rules it depends on are few enough to model, test and audit, and every one of them is exercised [Apeiron `docs/brief-2026-12-18-agent-zero-and-core.md`]. Review findings are judged against this as well as against the brief: a change can meet its acceptance criteria and still move away from the thesis (for example, by adding a step that needs a human, or surface that nothing exercises).

## One build step, end to end

```mermaid
sequenceDiagram
    participant O as Owner
    participant B as Builder (AI coding agent)
    participant S as Suites (local gate, test server)
    participant R as Reviewer (independent, read-only)
    O->>B: Brief with acceptance criteria (approved by owner)
    B->>B: Failing test first
    B->>B: Fix, tests, sabotage matrix, incident report
    B->>S: Full suite and matrices
    S-->>B: ALL OK or NOT VERIFIED, with the commit
    B->>R: Check-in: commit, results, which commit each matrix ran on, open questions
    R->>R: Read the diff, not the report; parallel sub-reviews by area
    R-->>B: Verdict and numbered findings, each fix with a named test
    B->>B: Fix findings (failing test first), re-run
    B->>R: Next check-in
    R-->>B: Ready for main
    B->>S: Matrices re-run on the merge candidate
    B->>O: Main moves only on a clean suite and review
```

### 1. The brief

Each piece of work starts from a written brief. A brief states why the work matters, the ground rules, and for each item **what** to build and its **acceptance** criteria, for example: "it passes, with receipts identical on all four validators", or "the mechanism has its own tests and a sabotage matrix" [Apeiron `docs/brief-2026-12-18-agent-zero-and-core.md`]. The brief also lists the owner questions each step depends on; the rule is not to build against an unanswered question, but to do the parts that do not depend on it.

### 2. Failing test first

Every item follows the same treatment: "a failing test first, a rules bump if consensus changes, a sabotage matrix, an incident report, a commit, and a push" [Apeiron `docs/worklist.md`]. The failing test is written before the fix and must fail on the unfixed code for the reason the defect describes. Review findings are sent back in the same form: each fix comes with the test that should fail before it.

### 3. The sabotage matrix

For each fix, the builder writes a script that puts the old defect back, and plausible variants, one at a time, and checks that a named test fails each time. The matrix is part of the definition of done. Survivors are resolved by strengthening tests, or recorded with the reason they cannot be caught. The method, its evidence and its failure modes are the subject of [AR-2](../papers/AR-2-breakage-testing/paper.md).

### 4. The incident report

Each defect or review finding gets a report: problem, evidence, root cause, prior art (verified citations), fix, verification (tests, sabotage matrix, live runs), threats to validity, what is still open, and how to reproduce [Apeiron `docs/research/incidents/README.md`]. A report records negative results, including sabotage rows that survived a first run and why.

### 5. The suites

A commit is pushed only when the local suite script prints `ALL OK <commit>`; any failed or skipped job prints `NOT VERIFIED <commit>` [Apeiron `scripts/ci/local_suite.sh`, incident CI-DARK]. The script runs everything the hosted CI configuration runs: formatting, the sabotage anchor check, determinism and other source checks, warnings as errors, correctness lints, the full test suite (failing if any unexpected panic was logged), a release-build replay check, dependency audits, the SDK suites, and end-to-end journeys of an agent against a real node. This local gate was introduced after the hosted CI stopped starting jobs for about two days without anyone noticing, during which a dependency-audit failure went unseen; the procedure since is to push only on `ALL OK` and to read the hosted CI result after every push [incident CI-DARK]. Full suites and matrices also run on a separate test server; on the development machine the suite runs inside its own memory-capped scope, after it once got its own terminal killed for memory pressure [incident SUITE-OOM].

### 6. The check-in

When a step is done, the builder reports: the commit, the suite result and test count, the sabotage results and **which commit each group of scripts ran on**, what changed since if the matrices did not run on the final commit, anything that went wrong in the runs (for example, results that were wrong because a different copy of a library was loaded), and open questions. Where the reviewer cannot read the repository directly, the builder pastes the diff hunks, one item per reply.

### 7. The review

The reviewer reads **the actual code**, not the check-in. In the project's later reviews this means taking read-only access to the repository, cloning the branch and reading `git diff <previous> <candidate>`; where only pasted hunks are available, the review says which parts were not seen and does not approve them. Large diffs are split by area among parallel read-only sub-reviewers (for example, one sub-reviewer per subsystem the diff touches, and one comparing the change with the plan), and the reviewer spot-checks their key claims in the code. Until 2026-12-21 reviewers did not build or run the code; claims that would need a run were marked as such ("my reading, not run"), and inferences were marked as inferences. Since then, sub-reviewers may also add **new test files in their own copy** that assert the correct behaviour, never editing an existing file, and the lead reviewer runs every one before relying on it. Each finding is graded `[run]` (a test shows it), `[traced]` (followed in code) or `[inferred]`, and a failing reviewer test is handed to the builder as the acceptance test for its fix. The first round run this way is described in [RN-1](../notes/RN-1-executable-review-findings-and-matrix-decay.md) §2.

Each review answers three questions, in this order:

1. **Was the goal met?** Item by item against the brief and its acceptance criteria, and against the thesis. Each item is marked confirmed (with the code read), or not.
2. **What more could be gained?** Improvements in function, quality of life, reliability or security that the step could reasonably include. These are labelled non-blocking.
3. **What holes remain?** Defects, unimplemented parts and gaps in kind (paths that reach the same effect without passing any guard in the diff). Each is given a severity (critical, high, medium, low), a proposed fix, and the **test that should fail before the fix**.

The review ends in a verdict: *in line* (continue), *not ready* (findings must be answered with code first), or *ready for main*, sometimes conditional ("once the matrix and the agent journeys are clean on this commit").

Review checks specific to sabotage matrices are listed in [AR-2](../papers/AR-2-breakage-testing/paper.md) §7.3: a row for every guard and an as-before row for the defect; named tests; how first-run survivors were resolved; the commit the matrix ran on; the baseline; and gaps in kind that no matrix can show.

### 8. Merging to main

Nothing moves to `main` without a clean suite on the candidate commit and a review that says it is ready. Before the move, the matrices are re-run on the final commit, or the reviewer verifies that every difference since they ran is irrelevant to them (comments, tests, documentation). This rule was added after a review found that scripts had been run per item on intermediate commits while later commits touched shared code.

## What the record shows the review finding

- **Defects in code that had passed its suite and matrix.** Of the 146 "Found" lines in the project's incident reports, 32 name a review [text search of `docs/research/incidents/`]. One example: answering a reviewer's nine questions about a change that had passed its suite led to nine further defects, among them a critical one in which a block proposer could include payments their senders never signed [incidents FAIL-JOURNAL, BLOCK-SIG].
- **Process defects.** Matrices run on the wrong commit; and, by reading the diff, a first version of a change that still copied two large collections whole on every write [incident FAIL-JOURNAL].
- **Requests for missing evidence.** Reviewers asked for specific sabotage rows and specific failing tests for new rules.

## Limits of this protocol

- **The reviewer is also an AI agent.** Its independence comes from separate context, read-only access and a different task, not from a different kind of reviewer. Common-mode blind spots between builder and reviewer are possible (see AR-2 §7.2). The project has had no external human security audit.
- **Reviews mostly read.** Until 2026-12-21 a finding about behaviour was confirmed by a test the builder wrote, not by the review. Reviewer-written tests now confirm some findings, but they are written by the same kind of AI session as the code, and a review still covers only what it reads and runs.
- **Coverage of a review is bounded by what it reads.** Large diffs are sampled by area; a review states what it did not see.
- **The owner remains the decision point** for scope and policy questions; the brief's rule is not to build against an unanswered one.
