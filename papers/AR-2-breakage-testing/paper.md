# Breakage Testing: Proving That Each Fix Is Guarded, with Sabotage Matrices for Consensus Code

| Field | Value |
|---|---|
| **ID** | AR-2 |
| **Title** | Breakage Testing: Proving That Each Fix Is Guarded, with Sabotage Matrices for Consensus Code |
| **Version** | 1.0 |
| **Date** | 2026-12-21 |
| **Status** | `draft` (experience report with measurements; not yet independently reviewed under §9 of the paper standard) |
| **Licence** | CC BY 4.0 (text); the reference tool is Apache-2.0 |
| **Authors** | Arcform LLC (Apeiron project) |
| **Abstract** | A regression test that fails on the unfixed code shows that a defect existed. It does not show that the test depends on the fix, or on each part of it. *Breakage testing* closes that gap: for every fix, the developer writes a small set of *sabotages*, edits that put the old defect, or a plausible variant of it, back into the code. A script applies each sabotage on its own, runs a named test, restores the code and records whether the test failed. The resulting *sabotage matrix* is part of the fix's definition of done and is kept as executable evidence. We relate the method to mutation testing (PIT, mutmut, cargo-mutants, Stryker), fault injection, N-version and differential testing, and regression testing, and argue that what differs is not the mechanism but the choice of mutants (targeted, derived from a known defect, written by the person who fixed it) and their life cycle (versioned, re-run on the merge candidate, anchors checked on every suite run). We report its use on Apeiron, an experimental blockchain written largely by an AI coding agent and checked by an independent reviewer: 119 scripts with 1,390 rows at commit `e6b37f6`; more than thirty incident reports in which a first run exposed a test that passed for the wrong reason, which we group into eight causes; the method's own failures (stale anchors, scripts that exited 0 with gaps, stale builds, misread compile errors); and a null result on cost, which the project did not measure. We publish a standard-library-only reference implementation. |

---

## Contents

1. [Introduction](#1-introduction)
2. [Background and related work](#2-background-and-related-work)
3. [Definitions](#3-definitions)
4. [The method](#4-the-method)
5. [Evidence from the Apeiron project](#5-evidence-from-the-apeiron-project)
6. [Failure modes of the method](#6-failure-modes-of-the-method)
7. [Breakage testing when code is written by AI coding agents](#7-breakage-testing-when-code-is-written-by-ai-coding-agents)
8. [Discussion](#8-discussion)
9. [Limitations](#9-limitations)
10. [Threats to validity](#10-threats-to-validity)
11. [Future work](#11-future-work)
12. [Reproducibility](#12-reproducibility)
13. [References](#13-references)

Evidence labels follow the project's convention ([methodology/evidence-labels.md](../../methodology/evidence-labels.md)): **[M]** measured in this project, **[S]** external source read and verified, **[P]** proved, **[I]** inference.

---

## 1. Introduction

A fix to a consensus rule is usually accompanied by a regression test that fails on the unfixed code and passes on the fixed code. That pair of runs proves less than it appears to. It proves that the test can observe *some* difference between the two versions. It does not prove that the test observes the fix, or every part of the fix. Three situations, all of which occurred in the project studied here, break the inference:

- **Masking.** A fix adds two guards in series. The original end-to-end test now fails at the first guard and never reaches the second, so removing the second guard leaves the test green. An early design note in the project put it as "the test that proved the defect could not prove the fix" [M: Apeiron design note AUD-S34].
- **Vacuity.** The test asserts an aggregate that a broken system also satisfies. In one case about 40 test sites counted "committed" transactions, and a transaction that fails is also committed; five tests passed whatever the code did [M: incident TEST-APPLIED].
- **Drift.** A later, unrelated change invalidates the test's fixture. After two unrelated rule changes, a conservation test meant to exercise a failed transfer sent one successful transfer and four refused ones; with the original defect planted back, it still passed [M: incident TEST-FAILXFER].

In each case the regression test was written, reviewed, and passed. What found the problem was running the test against the code with the defect deliberately put back.

**Breakage testing** makes that run systematic. For every fix, the person who wrote it lists *sabotages*: small edits that re-introduce the old defect exactly as it was, and plausible variants of it (the same guard with an off-by-one bound, one guard of a pair removed, the check moved after the write). A script applies each sabotage on its own, runs a named test, restores the code, and records whether the test failed. The table of results, the *sabotage matrix*, is part of the definition of done: a fix is not finished until every row is caught, or until a row that cannot be caught is written down with the reason.

The mechanism is mutation analysis [S: 1, 2], and we claim no new mechanism. Our claim is that a particular *selection* of mutants (few, targeted at one fix, derived from a known defect, written by the fixer) and a particular *life cycle* (versioned with the code, re-run on the merge candidate, checked for staleness on every suite run, read by a reviewer) give durable, reviewable evidence that general-purpose mutation tools are not designed to give. This matters more when code and tests are written by an AI coding agent: one author writing both the fix and its test is a common-mode risk, and a matrix is something an independent reviewer can re-run instead of trust.

### Contributions

1. A precise statement of breakage testing: definitions of a sabotage, a row, a matrix and its outcomes, *control rows* for showing that a general fix subsumes earlier specific ones, and the rules for writing rows (§3, §4).
2. A comparison with mutation testing, fault injection, N-version and differential testing, and regression testing, identifying what is shared and what differs (§2, Table 1).
3. Measurements from one project's use of the method on a Rust blockchain codebase: inventory, operator mix, adoption of safeguards, and growth over time (§5.1–§5.2).
4. A catalogue, drawn from incident reports, of tests that passed for the wrong reason and were exposed by a matrix's first run, grouped into eight causes (§5.3).
5. An account of the method's own failure modes, each tied to an incident in which the matrix itself was wrong (§5.5, §6).
6. A discussion of the method as a check on AI-written code under independent review (§7).
7. A standard-library-only reference implementation with tests and a worked example ([`tools/breakage-matrix/`](../../tools/breakage-matrix/README.md)).

### The system studied

Apeiron is an experimental, pre-production blockchain intended for autonomous software agents that hold their own keys. At the commit studied, `e6b37f6` of the Apeiron repository (2026-12-20), it has about 255,000 lines of Rust in 14 crates, 677 transaction types, Python and TypeScript SDKs, and more than 2,600 tests; it has had no external security audit [M: repository README and white paper; incident FAIL-JOURNAL for the type count; the project's review record for the test count]. Most of its code, tests and sabotage scripts were written by an AI coding agent working from written briefs, with each step checked by a separate reviewer (§7, and [methodology/review-protocol.md](../../methodology/review-protocol.md)). The Apeiron repository is private at the time of writing; this paper is written so that it can be read and the method reused without access to it, and every figure names the script, report or commit it comes from.

One batch of findings, a consensus-rules version whose follow-up work has not landed, is withheld from this paper; its sabotage script is included only in aggregate counts.

---

## 2. Background and related work

### 2.1 Mutation testing

Mutation analysis seeds small syntactic changes (*mutants*) into a program and measures how many of them the test suite detects ("kills"). DeMillo, Lipton and Sayward framed the idea in 1978 [S: 1]. Two hypotheses justify it. The *competent programmer hypothesis* holds that programs are close to correct, so real faults are small; the *coupling effect* holds that tests which detect simple faults also detect most complex ones [S: 2]. Jia and Harman's survey lists the method's two standing problems: the cost of executing many mutants, and the *equivalent mutant problem*, mutants that differ in syntax but not in behaviour, which no test can kill and which cannot all be detected automatically because program equivalence is undecidable [S: 2]. Papadakis et al. add the problem of *subsumed* and *redundant* mutants, which "inflate the mutation score with the unfortunate result of skewing the measurement" [S: 3].

Whether mutants stand in for real faults has been tested directly. Just et al. studied 357 real faults in five open-source programs and found "a statistically significant correlation between mutant detection and real fault detection", independent of code coverage [S: 4]. Several lines of work derive mutants from real defects instead of fixed operators: Brown et al.'s "wild-caught mutants" derive mutation operators from changes made by real programmers [S: 5], and Papadakis et al. summarise further work that mines operators from repositories or calibrates mutants to a project's past defects, including one result that randomly chosen mutants performed similarly to calibrated ones [S: 3].

Industrial practice has moved toward diff-scoped, review-time mutation. Google's system mutates only changed, covered lines, skips "arid" lines by a language-specific heuristic, and surfaces a few selected mutants in code review; it was used by about 6,000 engineers on the changes they author or review [S: 6].

### 2.2 Mutation testing tools

The four tools named in this paper differ in where they mutate and what they report:

- **PIT** (Java) mutates compiled bytecode with a fixed set of operators: conditional boundaries, negated conditionals, removed void calls, replaced return values and others [S: 7].
- **mutmut** (Python) writes mutated copies of modules into a separate `mutants/` directory and switches between mutants at run time; it warns that a mutant applied to the working tree should be under version control first [S: 8].
- **cargo-mutants** (Rust) replaces function bodies with values of the return type (for example `Ok(())` or `Default::default()`) and reports each mutant as *caught*, *missed*, *unviable* (does not compile) or *timeout*. An early version's documentation states that it copies the tree to a scratch directory and first checks that the unmutated tests pass [S: 9].
- **Stryker** (JavaScript, C#, Scala) defines mutant states including *killed*, *survived*, *no coverage*, *timeout*, *compile error* and *runtime error*, and computes the mutation score as detected over valid mutants, where *detected* includes timeouts [S: 10].

All four generate mutants from operators applied across a code base. The developer's work is to triage the survivors: add a test, or mark the mutant as equivalent or not worth testing [S: 9].

### 2.3 Fault injection, N-version and differential testing, regression testing

*Fault injection* deliberately introduces faults or errors into a running system to evaluate its dependability and its error detection and recovery mechanisms, across design, prototype and operational phases [S: 11]. *Chaos engineering* applies the same idea to production services, injecting failures to verify that a failure in a non-critical service does not cause an outage [S: 16]. The object under test is the system's tolerance mechanism, not the test suite.

*N-version programming* builds several independently written versions from one specification and compares their outputs at run time [S: 12]. Knight and Leveson's experiment with 27 independently written versions found that "the number of tests in which more than one program failed was substantially more than expected" under independence [S: 13]: independently written code fails together more often than independence predicts. *Differential testing* runs the same input through comparable implementations and flags divergence [S: 14]. Apeiron uses differential tests between its two transaction executors; one such test, which replaced every handler and compared two entry points, led to the discovery of a critical defect [M: incident BLOCK-SIG].

*Regression testing* re-runs tests after a change to check that existing behaviour is not broken; the research literature concentrates on minimising, selecting and prioritising regression tests as suites grow [S: 15].

### 2.4 Positioning

Table 1 places breakage testing against these techniques on the axes that matter for the question "is this fix guarded?".

**Table 1. Breakage testing and related techniques.**

| Axis | Operator-based mutation testing [S: 2, 7–10] | Fault injection / chaos [S: 11, 16] | N-version / differential [S: 12, 14] | Regression test of the fix | **Breakage testing** |
|---|---|---|---|---|---|
| What is evaluated | The test suite's sensitivity to small faults | The system's tolerance of faults | Agreement between implementations | That the defect no longer reproduces | That a named test depends on each part of a named fix |
| Where faults come from | Generic operators over all (or changed) code | Fault models (hardware, network, process) | None; differences arise naturally | The original defect, once | The original defect, exactly, plus variants the fixer judges plausible |
| Who writes them | The tool | The experimenter | n/a | The fixer | The fixer, reviewed by a second party |
| Number per fix | Tens to thousands, across the code | n/a | n/a | One scenario | Typically 2–30 (median 8 per script here) |
| Oracle | Any test fails | System-level health checks | Divergence between versions | The test's assertions | One named test (or small set) per row |
| Equivalent mutants | Many; triaged afterwards | n/a | n/a | n/a | Few, because rows are chosen; recorded as "not a row" with the reason |
| Life cycle | Run on demand or per change, results usually not versioned | Experiments, often in production | Continuous | Kept in the suite | Script versioned beside the code; re-run on the merge candidate; anchors checked on every suite run |
| Output | Score, list of survivors | Availability, error metrics | Divergences | Pass or fail | A matrix (row × outcome) kept with the incident report |
| Main cost | Execution of many mutants | Infrastructure, risk | Building n versions | None beyond the test | One rebuild and one test per row; maintaining anchors |

The comparison suggests that breakage testing is best understood as *hand-selected, defect-derived, first-order mutation analysis with a per-row oracle and a versioned life cycle*. Each element has precedent [S: 3, 5, 6, 9, 10]. We did not find, in the sources we read, the combination described as a mandatory, versioned artefact of each fix; this is a gap in our reading, not a claim of novelty. The project's paper standard already framed the topic as an experience report because "mutation testing is known" [M: Apeiron `docs/research/papers/README.md`].

---

## 3. Definitions

Let *P* be a program, *T* its test suite, and *F* a fix that turns an earlier program *P₀* (with defect *d*) into *P*. A fix usually consists of one or more *guards* g₁ … gₖ: checks, orderings, bounds or computations whose removal or alteration would let *d*, or a variant of it, happen again.

**Definition 1 (sabotage).** A *sabotage* *s* is an edit to *P*, given either as find/replace pairs (each anchor occurring a stated number of times) or as a unified diff, such that the edited program *Pₛ* is a plausible reintroduction of *d* or of a variant of *d*. A sabotage that reproduces *P₀*'s behaviour for *d* exactly is labelled *as before*.

**Definition 2 (row).** A *row* is a tuple (id, defect, description, *s*, *t*, expectation), where *t* is a test command that selects one named test or a small named set, and the expectation is *fail* (default) or *pass* (a control row, Definition 5).

**Definition 3 (outcome).** Running a row applies *s* alone to a clean copy of *P*, runs *t*, and restores *P*. The outcome is:

- **caught** if the expectation is *fail* and *t* ran and failed (or, for a control row, ran and passed);
- **missed** if *t* ran and the expectation did not hold;
- **errored** if the run proves nothing either way: the anchor did not match, the edited code did not build, the test did not run (for example, a filter matched no test), the run timed out, or the command could not start.

**Definition 4 (matrix; breakage-adequate).** The *matrix* of *F* is the set of its rows with their outcomes. *F* is *breakage-adequate* with respect to *T* if every row is caught, and every candidate sabotage that was considered and is not a row is recorded with the reason it is not (equivalent to *P*, unreachable by any input, or subsumed by another guard).

**Definition 5 (control row; prevented/returns pair).** Suppose a general fix *G* is meant to make an earlier specific fix *F* redundant. A *prevented* row removes *F* while keeping *G* and expects the test of *F*'s defect to **pass**. Its *returns* twin removes both *F* and *G* and expects the same test to **fail**.

The following propositions are elementary. We state them because each corresponds to an error the project made.

**Proposition 1 (what a caught row shows).** If a row is caught, the named test distinguishes *P* from *Pₛ* on the inputs it runs. If every row for guard gᵢ is caught, removing gᵢ in any of the listed ways is detected. *Proof:* by Definition 3, the test ran and failed on *Pₛ*, and by the baseline check (§4.3) it passed on *P*. Where a harness has no baseline check, the second premise must be established separately; otherwise a test that already fails "catches" every row (§5.5). ∎ [P]

The converse fails: a caught matrix says nothing about sabotages not listed, nor about defects the fix did not address.

**Proposition 2 (masking).** Let a fix add guards g₁ and g₂ in series on the path to an effect *e*, and let test *t* check that *e* does not happen on an input *x* that g₁ refuses. Then *t* fails on *P₀* and passes on *P*, yet the row "remove g₂" is missed. *Proof:* on *P* with g₂ removed, g₁ still refuses *x*, *e* does not happen, *t* passes. ∎ [P]

Hence a regression test that fails on the unfixed code is not evidence that each guard of the fix is tested. Each guard needs an input that passes every other guard and reaches it. Causes 1 and 2 in §5.3, which account for most of the reports there, are instances of this or of its relative, a guard that no test input reaches at all.

**Proposition 3 (a control row alone is uninformative).** A *prevented* row passes both when *G* really subsumes *F* and when the test no longer exercises the defect at all. Only if the *returns* twin is caught does the pair show that *G* prevents the defect. *Proof:* if the test cannot observe *d* on any program, it passes on *P* with *F* removed (prevented "holds") and also with *F* and *G* removed (returns is missed). Conversely, if returns is caught, the test observes *d* when both are absent, so prevented passing means *G* alone stops it on that input. ∎ [P]

**Proposition 4 (equivalence cannot be decided in general).** Deciding whether a missed row is equivalent to *P* is undecidable in general, as for any mutant [S: 2, 3]. A missed row therefore needs a human or reviewer judgement, recorded in writing; no tool can turn a miss into "equivalent" on its own. [S]

---

## 4. The method

### 4.1 Procedure

For each defect *d* that is fixed:

1. **Failing test first.** Write a test that fails on the unfixed code for the reason *d* describes. The project's work list makes this the first step of every item: "a failing test first, a rules bump if consensus changes, a sabotage matrix, an incident report, a commit, and a push" [M: Apeiron `docs/worklist.md`].
2. **Fix.** Implement the fix as one or more guards.
3. **Write the rows.** For each guard, write at least:
   - one *as before* row that reproduces the original defect;
   - one row per guard that removes or weakens that guard alone (forced condition, deleted statement, discarded result, changed bound);
   - rows for plausible variants: the same check on the other execution path, the check moved after the first write, the bound off by one, the identity check comparing the wrong field;
   - where a general fix replaces specific ones, a prevented/returns pair (Definition 5).
   Each row names the one test expected to fail.
4. **Run the matrix.** Every row is run on its own against the fixed code.
5. **Triage each survivor.** A missed row is one of three things:
   - a **test gap**: add or sharpen a test so that it reaches the guard and asserts the specific outcome, then re-run;
   - an **equivalent or unreachable guard**: do not count it; record it in the script as "not a row" with the reason;
   - a **harness error**: the row did not apply, the code did not build, or the test did not run; fix the row.
6. **Record.** The incident report states the matrix result ("16 of 16 caught"), and, where a first run had survivors, what they were and how they were resolved.
7. **Review.** An independent reviewer reads the diff, the tests and the matrix (§7).
8. **Re-run on the merge candidate.** Before the change reaches the main branch, the matrices are re-run on the final commit, or the reviewer confirms that nothing they depend on has changed since they ran.
9. **Keep it alive.** The script stays in the repository. A cheap anchor check runs in every suite and fails if any row no longer applies; the full matrix is re-run when code it covers changes.

Figure 1 shows the workflow.

**Figure 1. Breakage-testing workflow for one fix.**

```mermaid
flowchart TD
    A[Defect found<br/>incident opened] --> B[Write a test that fails<br/>on the unfixed code]
    B --> C[Implement the fix<br/>as one or more guards]
    C --> D[Write sabotage rows:<br/>'as before' + one per guard + variants]
    D --> E[Run each row alone<br/>on a clean copy]
    E --> F{Outcome of each row}
    F -- caught --> K[Row stands]
    F -- errored --> G[Fix the row:<br/>anchor, build, test filter]
    G --> E
    F -- missed --> H{Why?}
    H -- test gap --> I[Add or sharpen a test<br/>that reaches this guard]
    I --> E
    H -- equivalent or unreachable --> J[Record as 'not a row'<br/>with the reason]
    H -- guard is redundant --> R[Remove or keep as defence,<br/>record the reason]
    K --> L{All rows caught<br/>or explained?}
    J --> L
    R --> L
    L -- no --> E
    L -- yes --> M[Incident report states<br/>the matrix result]
    M --> N[Independent review:<br/>diff, tests, matrix]
    N -- changes asked --> D
    N -- approved --> O[Re-run matrices on<br/>the merge candidate]
    O --> P[Clean suite + review:<br/>merge to main]
    P --> Q[Anchor check on every suite run;<br/>full matrix when covered code changes]
    Q -. anchor stale or row missed .-> D
```

### 4.2 Rules for writing rows

The rules below are distilled from the project's scripts and from the incidents in §5; each is followed by the evidence for it.

- **One guard per row.** A row that removes two guards hides which one the test depends on (Proposition 2). Of 1,390 rows at `e6b37f6`, 9 make more than one edit: four are the second half of prevented/returns pairs (§5.4), which must remove two things by design, and five restore defects that needed two edits to recur [M: §5.1].
- **Name the test.** A row runs one named test, not the whole suite. This keeps runs short and makes the claim precise: *this* test guards *this* guard. It also exposes a test that fails for an unrelated reason less easily than a full-suite run would hide it.
- **The as-before row reproduces the defect, not a caricature of it.** The project marks these rows "(as before)" in their names; 187 of 1,390 rows carry the label [M].
- **Variants come from how the code could plausibly regress**, not from an operator list.
- **Assert the specific outcome.** A test of a refusal must check *which* refusal; a test of an effect must hold every other factor fixed. Both rules came from survivors (§5.3).

### 4.3 The harness

Apeiron's scripts share one harness pattern, copied into each script rather than imported [M: `scripts/sabotage/*.py` at `e6b37f6`]. Each script holds a list `S` of rows, each a tuple of name, file, anchor (`old`), replacement (`new`), test command and test name; a few scripts allow a list of edits per row. For each row it:

1. reads the file and requires the anchor to occur exactly once, else prints `SKIP(anchor)` and marks a gap;
2. copies the file to a backup, writes the sabotaged text;
3. runs `cargo test` for the named test (or `pytest`/`vitest` for SDK rows) with a shared build directory;
4. in a `finally` block, moves the backup back and refreshes the file's modification time, so the next build recompiles it;
5. classifies the output: `CAUGHT` if the test result reports a failure or a panic, `SURVIVED` otherwise; later scripts add `DID NOT COMPILE`, `NO SUCH TEST` or `DID NOT RUN`;
6. prints `ALL CAUGHT` or `GAPS` and exits non-zero on any gap.

The first and last steps, and the compile and did-not-run checks, were not in the first scripts. Each was added after a matrix gave a wrong answer (§5.5).

A separate check, `scripts/ci/check_sabotage_anchors.py`, parses every script without running it, evaluates each row's file and anchor, and fails if any anchor does not occur exactly once. It compiles nothing and runs in both the hosted CI configuration and the local suite script that gates every push [M: `.github/workflows/ci.yml`, `scripts/ci/local_suite.sh`].

The reference implementation ([`tools/breakage-matrix/`](../../tools/breakage-matrix/README.md)) generalises this harness: manifests in TOML or JSON, find/replace or unified-diff rows, a mandatory baseline run, a copy-or-journalled-in-place workspace, explicit *errored* outcomes, and Markdown and JSON output. Its worked example (two caught rows, one missed) runs in 0.22 s, 0.04–0.05 s per row, on a general-purpose x86 machine [M: `examples/toy-ledger`, 2026-12-21].

### 4.4 When matrices run

In the project, matrices run at three points [M: incident reports; project review records]:

- **When the fix is written,** for that fix's script, until every row is caught or explained.
- **On the merge candidate,** all scripts, before the main branch moves. A reviewer asked for this after finding that scripts had been run per item on intermediate commits while later commits touched shared code; later check-ins state which commit each group of scripts ran on and justify any difference (for example, "only comments, one test and three scripts changed since").
- **On every suite run, cheaply:** the anchor check, which catches rows that no longer apply without building anything.

The project does not run the full set of matrices on a calendar schedule; a scheduled run is a recommendation in §11, not a description of current practice.

---

## 5. Evidence from the Apeiron project

### 5.1 Inventory

**Table 2. Sabotage scripts and rows at commit `e6b37f6`** [M: `supporting/inventory.py` (a read-only parse of each script's `S` list) and `check_sabotage_anchors.py`, run 2026-12-21].

| Measure | Value |
|---|---|
| Sabotage scripts | 119 |
| Rows | 1,390 |
| Edits checked by the anchor check (a row may hold several) | 1,399, 0 stale |
| Rows per script: minimum / median / maximum | 1 / 8 / 162 |
| Rows labelled "(as before)", i.e. the original defect exactly | 187 (13%) |
| Rows with more than one edit | 9 |
| Distinct files sabotaged | 101 |
| Rows by target language: Rust / Python / TypeScript / TOML | 1,221 / 145 / 22 / 2 |
| Candidate rows recorded in scripts as "not a row" | 8 |
| Rows recorded as retired, with the reason | 9 |
| Incident reports (of 237) that mention a sabotage matrix | 177 |

The largest script (162 rows) covers the two SDKs and the agent-facing tool server; it undoes each guard the SDKs add, when its incident report was written it held 21 rows, nine of them on the boundary that keeps keys inside the signing process [M: incident MCP-KEYLESS]. The next largest cover the W3 series of economic fixes (63 rows) and the undo of failed transactions (42 rows) [M].

**Growth.** When the repository was first reformatted, 34 scripts with 363 rows had to be re-anchored [M: incident CI-1, 2026-12-01]. At the rules-144 step, the project's review record reports 118 scripts clean with 1,318 rows caught [M: project review record, 2026-12-20]. At `e6b37f6`, one day later, there are 119 scripts and 1,390 rows. The repository clone used here is shallow, so we do not report the date of the first script; the method is described as standard practice in the project's November 2026 combined research record, which attributes it to the lesson of design note AUD-S34 [M: `docs/research/archive/machine-economy-research-2026-11.md`].

### 5.2 What the rows do

We classified each row's first edit by a simple textual heuristic [M: [`supporting/inventory.py`](supporting/inventory.py); heuristic, not hand-checked]:

**Table 3. Edit kinds across 1,390 rows.**

| Edit kind | Rows | Share | Typical form |
|---|---|---|---|
| Force a condition | 295 | 21% | `if check {` → `if false && check {` |
| Delete whole statements | 172 | 12% | a line that settles, records or pays removed |
| Discard a result or check | 151 | 11% | `?` → `.ok()`; `check(x)?` → `Ok::<(), _>(())` |
| Delete part of an expression | 97 | 7% | one clause of a condition removed |
| Change a constant | 17 | 1% | depth limit 3 → 300 |
| Other rewrites | 655 | 47% | compute from the wrong field; take the old code path; reorder; replace a lookup by a fixed rate |
| Special (handled by the script) | 3 | <1% | e.g. insert a call that consumes a quota early |

Nearly half the rows are "other rewrites": hand-written changes that restore a specific wrong behaviour rather than apply a generic operator. These are the rows a general mutation tool would be least likely to generate, because they encode knowledge of how the defect actually happened (for example: "the consent signature does not name the parent", "the credit is computed at a fixed rate", "the receipts root ignores the outcome") [M: rows in `spawnconsent.py`, `w1.py`, `testapplied.py`]. The forced-condition and deletion rows, by contrast, overlap with standard operators such as PIT's negated conditionals and removed void calls [S: 7] and cargo-mutants' replacement of a body by `Ok(())` [S: 9].

**Safeguard adoption across scripts** [M: text search of the 119 scripts by `supporting/inventory.py`]:

| Safeguard | Scripts that have it |
|---|---|
| Non-zero exit when any row is not caught | 119 |
| Restore with a refreshed modification time | 116 |
| Report a sabotage that does not compile separately | 48 |
| Per-run timeout | 48 |
| Report a test that did not run (filter matched nothing) | 47 |
| Require the tests to pass before any sabotage (baseline) | 5 |

The uneven adoption reflects the history in §5.5: each safeguard was added after a specific failure, mostly to new scripts and to scripts that were touched afterwards. A shared library would have spread each fix to every script at once; §6.5 discusses that choice.

### 5.3 Tests that passed for the wrong reason

The most useful output of a matrix is a survivor on its first run. We read every incident report that our text search found recording one, and the reports those cite. Table 4 groups them by cause. Reports that touch areas still under work are left out (see the disclosure note in §1).

**Table 4. First-run survivors, by cause** [M: incident reports named; each states the survivor and the resolution].

| # | Cause | What happened | Reports |
|---|---|---|---|
| 1 | **Masked by an earlier guard** (Proposition 2) | The test's input was refused by a different check first, so the guard under test was never reached. Examples: an oversized test blob also failed its hash check; a voting party was not a validator, so the validator check refused it first; a tamper test flipped a byte that a name or algorithm-identifier check already refused, so two signature checks were never exercised; an eligibility test broke two rules at once and three guards survived. | ARB-4a, ARB-4b, ARB-4c, D17 (SLA claims), DEC-4, VS-1, W7-AMD; design note AUD-S34; one OVF-2 first run (from the review record) |
| 2 | **Path never reached by any test** | No test drove the code to the guarded branch: a presigned execution path that the block executor never used; an auditor suspended after revealing; a stake held by agent id alone; a claim against one of two services of the same provider; a suspended worker past its cooldown but short of stake. | AUD-ABSENT-2, AUD-ABSENT-5, CU-REPAY, DEC-2, GW-END-HOLDINGS, SVC-DELIST, WRK-JAIL, D17 (no-response) |
| 3 | **No assertion on the thing that matters** | Seven rows of one matrix survived because those sites had "no test of who gets paid". | W3 (slash destinations) |
| 4 | **Oracle accepts any failure** | Tests accepted any refusal as the right one (three rows); a test that expected an error passed when the sabotaged handler panicked instead. Since panics are now caught and turned into failed transactions, a test that expects "some failure" passes on a crash. | MCP-KEYLESS, FAIL-JOURNAL |
| 5 | **Expected value computed by the code under test** | A test computed its "150%" expectation by calling the function under test, so a sabotaged function agreed with itself. The test now pins the figure from first principles. | GA-K1 |
| 6 | **Fixture invalidated by a later change** | A conservation test's transfers stopped failing for the intended reason after two unrelated rule changes; an earlier defect's own test stopped reaching its code after the feature was disabled at genesis; a bid test's ceiling equalled the converted price, so the ceiling row could not fail. | TEST-FAILXFER, FAIL-JOURNAL (RB-1), W1 |
| 7 | **Aggregate assertion satisfied by a broken system** | Tests asserted counts of committed transactions; failed transactions are committed too. Each of five planted defects survived the old test it targeted and is caught by the strengthened one. A receipts-root test compared two different transactions, so the roots differed by hash alone. | TEST-APPLIED, TEST-RECEIPT-ROOT |
| 8 | **Measurement dominated by an unrelated cost** | A timing test meant to catch a linear scan at admission timed signature verification as well (about 9.6 ms per transaction in debug); the scan's cost was lost in it, and the sabotaged scan passed. The fixed test times only the work under the lock and calibrates its bound against a measured scan. | TEST-MEMPOOL-FLAKE |

Three observations follow.

**Masking and unreached paths dominate.** Causes 1 and 2 together account for most of the reports. Both are consequences of Proposition 2: a regression test written to show that a defect existed tends to use the attack that the defect allowed, and once the fix adds several guards, the attack stops at the first one. The cure is a test per guard, with an input crafted to pass every other guard. The project now writes it down as a rule in its reports, for example "each case now breaks exactly one rule" [M: VS-1] and "a new test of a refusal should ask for the refusal by name" [M: FAIL-JOURNAL].

**Survivors also find redundant code.** In D17 (no-response escalation), a survivor revealed an expiry check that duplicated the refund's own, and the duplicate was removed "so the refund is the single definition". In WRK-JAIL, the new test written for a survivor then showed that the rule the row removed was redundant with a shared check [M]. Matrices therefore simplify code as well as strengthen tests.

**First-run catch rates are high but not perfect.** Reports that state one give 14 of 15, 20 of 21, 26 of 27 and 27 of 29; seven reports state "caught on the first run" [M: AUD-ABSENT-5, SVC-DELIST, WRK-JAIL, GW-END-HOLDINGS; text search]. The review records add 88 of 91 SDK and tool-server rows, and 119 of 120 rows for another step [M: project review records, 2026-12-19]. So roughly 1 to 7 per cent of rows survived a first run, in code whose regression tests already passed. Without a denominator for all fixes, this is not a project-wide rate (§10).

### 5.4 Control rows: does a general fix subsume specific ones?

The FAIL-JOURNAL change replaced per-handler undo logic with one mechanism: a failed transaction returns the state to what it was before its handler ran, then charges the nonce and fee [M: incident FAIL-JOURNAL]. Its matrix includes, besides 31 ordinary rows, prevented/returns pairs for four earlier defects whose specific fixes the general undo should make redundant:

**Table 5. Prevented/returns pairs in the FAIL-JOURNAL matrix** [M: `scripts/sabotage/failjournal.py`; incident FAIL-JOURNAL].

| Earlier defect | Its own fix removed, general undo in place ("prevented") | Its fix and the undo removed ("returns") |
|---|---|---|
| RB-1 (a failed transaction left a partial write) | test passes | test fails |
| MOD-1 (money created by a failed module call) | test passes; the specific fix is already gone from the code | all three tests fail |
| VAL-REFUSED (validator rewards lost on a refused change) | test passes | test fails |
| SIGN-KIND (a refused worker registration had already joined and paid) | test passes | test fails |

Building the pair found a dead test. RB-1's own test had stopped reaching its code: a later change disabled the feature at genesis, so the test's requests were refused before they reached the guarded quota, and the "returns" row was at first not caught. A new test now covers it [M: incident FAIL-JOURNAL]. This is Proposition 3 in practice: without the returns row, the prevented row for RB-1 would have "passed" for the wrong reason.

### 5.5 When the matrix itself was wrong

A matrix is a program, and it has bugs. Table 6 lists the harness defects the project found, in rough date order. Each one produced a wrong matrix at least once.

**Table 6. Harness defects and their fixes** [M: incident reports and review records named].

| Defect in the harness | Effect | Fix | Source |
|---|---|---|---|
| A test run stopped at the first failing test binary | Later binaries silently not run | Run with no-fail-fast | C4 |
| Restore kept the backup's older modification time | The build tool kept the sabotaged binary; the next row ran against it | Refresh the modification time on restore (116 scripts) | VS-1 |
| A sabotage that did not compile was read as "survived" | Two rows looked uncaught | Detect compile errors; report them apart | MODEL-REG |
| Anchors went stale as code moved; the script printed `SKIP(anchor)` and continued | 25 rows had silently stopped testing their guards before a reformat; 15 more broke in it | Re-anchor; add the anchor check to CI and the local suite | CI-1 |
| A journey test was already failing before sabotage | Two rows marked caught that proved nothing | Require each test to pass before any sabotage | MCP-KEYLESS (agent-zero script) |
| About 100 scripts reported success by exit code even with a row uncaught | A gap was visible only to someone reading the log | Exit non-zero on any gap | FAIL-JOURNAL |
| The interpreter loaded a different copy of the code than the one sabotaged | Two rows looked uncaught | Make the test load the code under test; re-run | project review record |
| Files were edited while a matrix was running | One row looked uncaught | Re-run; do not edit files under a running matrix | project review record |
| Matrices run on intermediate commits, not the merge candidate | Results did not describe the code being merged | Re-run on the final commit or justify each difference | project review record |

None of these defects made the code wrong. Each made the *evidence* wrong, in both directions: stale anchors and exit-0 scripts hid gaps; compile errors and the wrong copy of the code invented them. A matrix that reports what it did not do is worse than none, because it is believed. The reference tool makes most of these fixes its defaults; running in a private copy of the tree also protects against edits made while it runs (see its README).

### 5.6 Recorded non-rows and retired rows

The scripts record 8 candidate rows that were not added and 9 rows that were retired, each with a reason [M: comments in the scripts]. The reasons fall into three kinds:

- **Equivalent to the fixed code.** "The 'still owed' guard is redundant with the arithmetic (owed = max − repaid = 0 once repaid). Measured 2026-11-28: that sabotage survives for that reason" [M: `d14_d16.py`]. Re-flagging a transaction type for the parallel engine "changes nothing" because its parallel arm was deleted [M: `val2_reward_settlement.py`].
- **Unreachable by any input.** A backstop check in the ledger behind an equal handler pre-check "no handler path reaches, so undoing only that survives by design" [M: `termlock.py`]; the sender-balance restore after a failed heartbeat action "mirrors what a failed signed transaction undoes, but none of the three beat handlers writes to the sender before failing" [M: `item6.py`].
- **Made redundant by a structural fix.** After all consensus state moved to ordered containers (incident D-8), rows that removed an explicit sort were retired: the sort "is a no-op (kept in code as defence)" [M: `d9_d11.py`, `val2_reward_settlement.py`].

Writing these down matters for two reasons. It prevents the same candidate from being tried, failing and confusing the next person. And it makes the residual risk explicit: a guard "kept as defence" is code that no test checks.

### 5.7 Cost: a null result

The project did not record the wall-clock time of a full matrix run, nor per-row times. We therefore cannot report the method's cost from measurement, and we do not estimate it from memory. What the sources do support:

- Each row costs one incremental rebuild of the crate containing the sabotaged file, and one run of one named test [M: harness, §4.3]. For a large Rust workspace in debug mode, the rebuild dominates [I].
- The full set is run in parallel lanes on a multi-core test server, beside the full suite, using threads the suite leaves free [M: project review records].
- The heavy cost is building, not testing, and it interacts with memory: the project's suite once got its own terminal killed by the operating system's out-of-memory daemon while linking dozens of large debug test binaries at once, and the report notes that "a sabotage matrix that rebuilds the node tests is not small" [M: incident SUITE-OOM, on a 32-thread workstation with 62 GB of RAM].

A simple model [I]: a matrix of *n* rows costs about *n* × (*b* + *t*), where *b* is the incremental build time of the sabotaged crate and *t* the run time of the named test, and *n* is about 8 per fix (median). Compared with operator-based mutation of the whole code base, the number of mutants is small; compared with no matrix, the cost per fix is *n* extra build-and-test cycles. Measuring *b* and *t* across the 119 scripts is listed in §11.

---

## 6. Failure modes of the method

### 6.1 Equivalent mutants

Equivalent mutants are fewer than in operator-based mutation, because rows are chosen, but they occur (§5.6, and in the reference tool's example). They cannot be recognised mechanically in general (Proposition 4). The method's answer is procedural: a missed row must be explained in writing, and the explanation is part of the review. The cost is that a wrong explanation ("this guard is unreachable") hides a real gap. In two cases in §5.3 (D17, WRK-JAIL), working on a survivor showed that a guard was redundant rather than untested; the opposite mistake, calling a real gap redundant, is possible and would be invisible.

### 6.2 Rows too close to the fix

A row written by the fixer tends to undo exactly what the fixer did, in the place the fixer did it. It will not find the same defect on another path, which is often where the next defect is. The project's critical BLOCK-SIG defect is an example: signature checks existed in one executor and at mempool admission, and every test of a bad signature went through one of those; none put a forged transaction directly into a block, so the parallel executor's missing check was never exercised [M: incident BLOCK-SIG]. A matrix for the existing checks would have been all caught. What found it was a differential test that compared two entry points over every transaction type. Breakage testing tells you whether the guards you wrote are tested; it does not tell you whether you wrote all the guards.

Mitigations: write variant rows for every other path to the same effect (for example, "Block-STM alone stops reading delegates" [M: `stmauth.py`, cited in TEST-FUZZ-BIAS]), and let someone other than the fixer propose rows (§7).

### 6.3 Maintenance cost and stale anchors

Rows are textual. Every refactor of guarded code can break an anchor. The project's experience at the reformat (40 of 363 rows re-anchored by hand, 25 of them already stale) shows the risk of not checking [M: CI-1]. With the anchor check in every suite, a stale row now fails the build of the change that made it stale, which moves the cost to the author of that change, who is best placed to re-point the row. The cost does not disappear: a large refactor will touch many rows.

Anchors as exact text have a second weakness: an anchor can still match after a refactor that moved the *meaning* elsewhere, so the row applies, the test fails, and the row is "caught" for a reason unrelated to the original guard. We have no instance of this in the sources, but nothing in the harness would detect it [I].

### 6.4 Flakiness and timing

A flaky test makes rows flaky. Two failure directions matter: a test that fails at random catches sabotages it does not detect; a test that times out may be counted as caught by tools that treat timeouts as detection [S: 10]. The project found several timing tests that were both flaky and insensitive: the admission-cost test above, and a stall test whose 10-second watchdog included the setup it was not meant to time (generating 60 post-quantum key pairs and signing about 70 transactions in a debug build) [M: TEST-MEMPOOL-FLAKE, TEST-FLAKE-PGSTALL]. In both, the fix was to bound the work done rather than the time taken where possible, and, where a time bound is unavoidable, to calibrate it against the measured cost of the regression it guards. The sabotage then confirms the calibration: in TEST-FLAKE-PGSTALL, the restored defect produced 135,555 re-executions for 70 transactions against a bound of n² = 4,900, caught in the first round without waiting for the watchdog [M].

One report records the limit case: a rule whose effect appears only after a timeout longer than its test waits; the rule "is read, not tested" [M: WRK-RETRY-2]. Some guards are cheaper to review than to test, and the matrix should say so.

### 6.5 Copy-pasted harness

Apeiron's harness is copied into each script. This made each script self-contained and easy to run alone, and it is why each harness fix (§5.5) reached the scripts at different times: at `e6b37f6`, 5 of 119 scripts check that the tests pass before sabotage, and 48 detect compile errors [M: §5.2]. A shared library, or a manifest-driven tool like the reference implementation, applies each safeguard to every row. We recommend the latter for new projects.

### 6.6 What the method cannot see

- **Missing guards** (§6.2).
- **Guards behind other guards**, until a test reaches each one (Proposition 2; §5.3).
- **Defects outside the fix's scope**, including composition failures between fixes. The project's combined research record found nineteen defects that unit-level tests had passed, eleven of them only on a live multi-validator network [M: archive record]; matrices on unit tests do not replace whole-system runs.
- **Defects in the test oracle shared by all rows.** If a conservation helper is itself wrong, every row that relies on it inherits the error (§10).

---

## 7. Breakage testing when code is written by AI coding agents

### 7.1 The setting

In this project, each build step is written by an AI coding agent from a written brief with acceptance criteria. The agent writes the fix, the tests, the sabotage script and the incident report, runs the suite, and reports back. A separate reviewer, in this project another AI agent session with read-only access to the repository, which may dispatch parallel read-only sub-reviewers by area, reads the actual diff against the brief, the acceptance criteria and the project's thesis, and returns a verdict with numbered findings before anything reaches the main branch [M: project review records; [review-protocol.md](../../methodology/review-protocol.md)]. The project owner sets the briefs and decides scope questions; at one stage, every consensus rule needed the owner's approval before merge [M: `docs/brief-2026-12-18-agent-zero-and-core.md`].

### 7.2 Why the matrix matters more here

**Common mode.** When one author writes both the fix and its test, a misunderstanding of the defect can appear in both, and the test then confirms the misunderstanding. Knight and Leveson found that even independently written versions fail together more often than independence predicts [S: 13]; a fix and its test written in the same session are not even nominally independent. One incident report makes the point about itself: a lying-worker end-to-end test passed four times "by luck", and was "written by the same session that had just removed five such tests" [M: TEST-E2E-LIAR]. A matrix does not remove the common mode, but it converts one of its consequences (a test that does not depend on the fix) into a visible, failing row.

**Reports are not evidence.** An agent's summary of its own work can be wrong in good faith. The project's review rule is to read the code, not the report, and the review records show why: in one step the matrices had run on intermediate commits, and in another, answering a reviewer's nine questions about a change that had already passed its suite and matrix led to nine further defects, among them the critical BLOCK-SIG [M: project review records; incidents FAIL-JOURNAL, BLOCK-SIG]. A matrix is a claim that the reviewer can re-run.

### 7.3 What the reviewer checks

From the review records, a reviewer of a fix with a matrix checks [M: project review records]:

1. **Coverage of guards.** Is there a row for every guard in the diff, and an as-before row for the defect? Reviewers asked for specific missing rows (for example, a row for a new rule that challenge answers be checkable).
2. **Named tests.** Does each row name a test that exists and that targets this guard, rather than the whole suite?
3. **First-run survivors.** Were survivors resolved by sharpening tests, or explained away? An explanation of "equivalent" or "unreachable" is a claim to be checked against the code.
4. **The commit.** Did the matrix run on the commit being merged? If not, is every difference since then provably irrelevant (comments, tests, docs)?
5. **The baseline.** Did each test pass before sabotage?
6. **Gaps in kind.** Which paths reach the same effect without passing through any guard in the diff (§6.2)? This is the question a matrix cannot answer and a reviewer must.

Review findings are themselves a source of new rows: of the 146 "Found" lines in incident reports, 32 name a review [M: text search of the reports].

### 7.4 Division of labour

The project's experience suggests a division: the agent that writes the fix writes the as-before rows and the obvious variants, because it knows the defect best; the reviewer proposes variant rows for other paths, because it did not write the code and is less likely to share its blind spots; and the harness enforces the mechanics (baseline, anchors, exit codes) that neither should be trusted to remember. We state this as practice observed in one project [I], not as a tested claim.

### 7.5 Risks specific to agents

- **Rows written to pass.** An agent asked to produce an all-caught matrix can satisfy the request by choosing rows that are easy to catch. The reviewer's check of guard coverage (§7.3, item 1) is the counter.
- **Over-fitted tests.** An agent resolving a survivor may write a test coupled to the sabotage text rather than to observable behaviour. cargo-mutants' guidance to test "observable public-API behavior rather than the specific mutation" applies [S: 9].
- **Explaining survivors away.** "Equivalent" is an easy word to write. The project's convention of stating the measurement ("measured 2026-11-28: that sabotage survives for that reason") and the mechanism makes such claims checkable.

---

## 8. Discussion

**What is new, and what is not.** The mechanism is mutation analysis; the selection of mutants from a known defect has precedent [S: 3, 5]; diff-scoped mutation shown in code review is established industrial practice [S: 6]. What this report adds is evidence from one project that a small, hand-written, defect-derived set of mutants per fix, kept as an executable artefact with the fix and re-checked on every suite run, repeatedly found tests that passed for the wrong reason (§5.3), and that the harness around it needs the same care as the code (§5.5).

**Complement, not replacement.** Operator-based tools and breakage matrices answer different questions. A tool like cargo-mutants asks "which code could be trivially wrong without any test noticing?" across a code base [S: 9]. A matrix asks "does this test depend on each part of this fix?". The first finds untested code nobody thought about; the second gives a reviewer a precise, durable claim about the code somebody just changed. We expect a project to benefit from both: periodic operator-based runs to find unexpected gaps, and matrices as the definition of done for each fix [I].

**Consensus code.** The method suits code where a defect is costly, a fix is a small set of identifiable guards, and defect classes recur: authorisation checks, conservation of money, ordering for determinism, bounds on work. It suits less well code whose correctness is statistical (fee markets, matching), where a sabotage changes a distribution rather than an outcome; there the project relies on measurement harnesses instead [M: archive record]. For adoption, the evidence suggests starting with the as-before row, a baseline check and a non-zero exit, then an anchor check in CI, then one row per guard [I].



---

## 9. Limitations

- **One project, one team.** All evidence comes from one codebase written largely by one AI coding agent and reviewed by one reviewing process over about three weeks of the history available to us (the repository clone used is shallow). The causes in Table 4 may reflect that team's habits.
- **No measured cost.** The project did not record matrix run times (§5.7).
- **Counts are of scripts and rows, not of defects prevented.** We cannot say how many regressions the matrices prevented after they were written; a prevented regression leaves no trace.
- **The operator classification is heuristic** (Table 3) and was not checked row by row.
- **First-run survivors are self-reported** in incident reports written by the same agent that wrote the code. Survivors not reported are not counted. We read every report that mentions a first run; reports that touch areas still under work were excluded.
- **No comparison with an operator-based tool on the same code.** We did not run cargo-mutants or another tool on Apeiron to compare which gaps each finds.
- **The reference tool is new.** It is tested on its own unit tests and on a toy example, not on a large project.

## 10. Threats to validity

**Internal validity.** (a) Several harness defects (§5.5) mean that some historical matrix results were wrong. The project re-ran affected scripts after each fix, but older incident reports may predate a fix; for the stale-build defect the project argues, without a re-run, that every row was caught by some test and the full suites that followed passed [M: VS-1]. (b) A shared test oracle (for example a conservation helper) used by many rows would make their outcomes correlated; we did not audit the oracles. (c) The counts in §5.1 are from a static parse of the scripts; a row whose arguments are computed at run time could be counted differently.

**External validity.** Apeiron is a Rust codebase with a large integration-test suite and fast incremental builds of individual crates; per-row cost and the share of rows that compile will differ for languages without incremental builds, or for code tested mainly end to end. The AI-agent setting (§7) is one configuration of agent and reviewer; other agents may write tests with different failure patterns.

**Construct validity.** "Caught" means the named test failed. It does not mean the test failed *because of* the guard: a sabotage can break something unrelated (for example, a compile-time type change that makes a different assertion fail). The harness reduces this by naming one test per row and separating compile failures, but it cannot rule it out. Conversely, "missed" conflates test gaps, equivalent mutants and redundant guards (§6.1); the split between them in §5.6 relies on the author's written reasons.

## 11. Future work

1. **Measure cost.** Record per-row build and test times for all 119 scripts on one machine, and report the distribution and the total.
2. **Compare with cargo-mutants** on the same crates: which gaps does each find that the other misses, and at what cost?
3. **Run matrices on a schedule.** A nightly run of all scripts against the main branch would find rows that a change outside their file made obsolete in meaning, which the anchor check cannot see.
4. **Move Apeiron's scripts to a manifest-driven harness** like the reference tool, so that each safeguard applies to every row.
5. **Reviewer-proposed rows.** Track which rows were proposed by the reviewer rather than the author, and whether they find more survivors (§7.4).
6. **Semantic anchors.** Anchor rows to syntax-tree locations (function and statement) rather than text, to survive formatting and detect moved meaning.
7. **Independent review of this paper** under §9 of the project's paper standard, before its status moves past `draft`.

## 12. Reproducibility

Full instructions are in [README.md](README.md#reproducing-the-figures) and [methodology/reproducibility.md](../../methodology/reproducibility.md). In brief:

- **Reference tool and example (public):** `python -m unittest discover -s tests -t .` and `python -m breakage_matrix run examples/toy-ledger/manifest.toml` in `tools/breakage-matrix/`. Expected: 35 tests pass; the example reports 2 of 3 caught, 1 missed, exit status 1.
- **Inventory (Table 2, Table 3, safeguard adoption):** require the Apeiron repository at commit `e6b37f6` (private at the time of writing). The anchor count is `python3 scripts/ci/check_sabotage_anchors.py` (expected: "1399 sabotage rows checked, 0 stale"). The row count, labels, edit kinds and safeguard counts come from [`supporting/inventory.py`](supporting/inventory.py), which parses each script's `S` list without running it.
- **Incident-derived figures (Tables 4–6):** each row names the incident report it comes from; those reports are in the Apeiron repository under `docs/research/incidents/`.

---

## 13. References

All external sources were accessed on 2026-12-21. [references.md](references.md) records what was checked in each.

1. R. A. DeMillo, R. J. Lipton, F. G. Sayward. "Hints on Test Data Selection: Help for the Practicing Programmer." *IEEE Computer* 11(4):34–41, 1978. doi:10.1109/C-M.1978.218136. Record: https://researchr.org/publication/DeMilloLS78-0/bibtex
2. Y. Jia, M. Harman. "An Analysis and Survey of the Development of Mutation Testing." *IEEE Transactions on Software Engineering* 37(5):649–678, 2011. doi:10.1109/TSE.2010.62. Record: https://researchr.org/publication/JiaH11-0/bibtex ; text read: https://web.eecs.umich.edu/~weimerw/2020-481F/readings/mutation-testing.pdf
3. M. Papadakis, M. Kintis, J. Zhang, Y. Jia, Y. Le Traon, M. Harman. "Mutation Testing Advances: An Analysis and Survey." *Advances in Computers*, Elsevier, 2019. Record: https://orbilu.uni.lu/handle/10993/31612 ; preprint read: https://mutationtesting.uni.lu/survey.pdf
4. R. Just, D. Jalali, L. Inozemtseva, M. D. Ernst, R. Holmes, G. Fraser. "Are Mutants a Valid Substitute for Real Faults in Software Testing?" *FSE 2014*, pp. 654–665. https://homes.cs.washington.edu/~mernst/pubs/mutation-effectiveness-fse2014-abstract.html
5. D. B. Brown, M. Vaughn, B. Liblit, T. Reps. "The Care and Feeding of Wild-Caught Mutants." *ESEC/FSE 2017*, pp. 511–522. doi:10.1145/3106237.3106280. https://research.cs.wisc.edu/wpis/abstracts/fse17.abs.html
6. G. Petrović, M. Ivanković. "State of Mutation Testing at Google." *ICSE-SEIP 2018*. https://research.google/pubs/state-of-mutation-testing-at-google/
7. PIT. "Mutation operators." https://pitest.org/quickstart/mutators
8. mutmut. "mutmut – python mutation tester" (documentation). https://mutmut.readthedocs.io
9. cargo-mutants. "Using the results." https://mutants.rs/using-results.html ; and README of version 0.2.3: https://docs.rs/crate/cargo-mutants/0.2.3/source/README.md
10. Stryker Mutator. "Mutant states and metrics." https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/
11. M.-C. Hsueh, T. K. Tsai, R. K. Iyer. "Fault Injection Techniques and Tools." *IEEE Computer*, April 1997. https://ntrs.nasa.gov/citations/19970022435
12. A. Avizienis. "The N-Version Approach to Fault-Tolerant Software." *IEEE Transactions on Software Engineering* 11(12):1491–1501, 1985. https://researchr.org/publication/Avizienis85/bibtex
13. J. C. Knight, N. G. Leveson. "An Experimental Evaluation of the Assumption of Independence in Multi-Version Programming." University of Virginia, Department of Computer Science technical report (as catalogued). https://libraopen.lib.virginia.edu/public_view/jd472w463
14. W. M. McKeeman. "Differential Testing for Software." *Digital Technical Journal* 10(1):100–107, 1998. Verified through its citation in https://en.wikipedia.org/wiki/Differential_testing (secondary record; the original was not read).
15. S. Yoo, M. Harman. "Regression Testing Minimization, Selection and Prioritization: A Survey." *Software Testing, Verification and Reliability* 22(2):67–120, 2012. https://dspace.kaist.ac.kr/handle/10203/200853 ; authors: https://acawiki.org/Regression_testing_minimization,_selection_and_prioritization:_a_survey
16. A. Basiri, A. Blohowiak, L. Hochstein, C. Rosenthal. "A Platform for Automating Chaos Experiments." arXiv:1702.05849, 2017 (doi:10.1109/ISSREW.2016.52). https://arxiv.org/abs/1702.05849

**Apeiron sources** (repository private at the time of writing; commit `e6b37f6`): `scripts/sabotage/*.py`; `scripts/ci/check_sabotage_anchors.py`; `scripts/ci/local_suite.sh`; `.github/workflows/ci.yml`; `docs/research/incidents/` (reports named in the text); `docs/research/papers/README.md`; `docs/research/archive/machine-economy-research-2026-11.md`; `docs/aud-s34-dispute-authentication.md`; `docs/worklist.md`; `docs/brief-2026-12-18-agent-zero-and-core.md`. Internal review records are cited only for facts about process and are not published.
