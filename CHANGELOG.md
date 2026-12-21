# Changelog

All notable changes to this repository are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and releases use
[Semantic Versioning](https://semver.org/) for the repository as a whole. Each
paper also carries its own version in its front matter.

## [1.3.0] - 2026-12-21

Research from the third review of Apeiron consensus-rules version 145 (Apeiron main moved to `215ae47`).

### Added
- RN-2, *Reviewer tests across rounds, and checking that metered execution is deterministic*: the previous round's 13 failing reviewer tests re-run on the new code (8 now pass, 2 fixed but outdated because they asserted a mechanism, 1 still fails, 2 deferred); a 40-run, 8-thread test showing a metered contract call charges exactly the same on every concurrent run, on two commits; a new harness hazard (concurrent use of a matrix working copy); a checklist.
- Research question B8 (measuring how much of a review is followed through).
- README: a findings row for RN-2.

### Changed
- Incident data: withheld count updated from 58 to 63, with the source set at 256 reports (179 catalogued, 14 out of scope). The five new reports are fixed on Apeiron main, but each relates to an item that is still open, and rules version 145 has not shipped. No catalogue row was added or changed.
- Roadmap: quarterly releases are now named by target date, since research notes take the next minor version as they ship.

## [1.2.0] - 2026-12-21

First release from the review cycle of the Apeiron build: each reviewed build step now adds what it showed, and this one covers the review round for consensus-rules version 145 (Apeiron main moved to `f6175ef`).

### Added
- `notes/`: a series of dated research notes, one per review round, with an index.
- RN-1, *Executable review findings, matrix decay, and a guard that could not fail*: reviewers who write failing tests (24 tests, 13 failing on the reviewed code, handed to the builder as acceptance tests); 3 of 6 sabotage scripts that needed attention were broken by later, unrelated changes; a height limit that was true for every input (with a proof), found only by a surviving sabotage row; a proposed rule for retiring surviving rows; a checklist.
- Research questions B5 (how fast sabotage matrices decay), B6 (do reviewer-written failing tests find different defects) and B7 (telling a vacuous guard from an equivalent row).
- README: a findings row for RN-1, the notes directory and the research-note cadence.

### Changed
- Review protocol: reviewers may now write new failing tests in their own copy, graded `[run]`, `[traced]` or `[inferred]`; the limits section says what this does and does not change.
- Governance: research notes are a way material enters, a minor version, and part of a monthly release; they follow the disclosure gate.
- Roadmap: the planned Q1 2027 release is renumbered 1.3, and the dataset release with it v1.3.
- Incident data: withheld count updated from 44 to 58, with the source set at 251 reports (179 catalogued, 14 out of scope). The 14 new reports belong to consensus-rules version 145, which is on Apeiron main but not activated, and each relates to an item that is still open. No catalogue row was added or changed.

## [1.1.1] - 2026-12-21

### Security
- `breakage-matrix`: every file a row edits, checks or restores is now resolved, links included, and refused if it lies outside the project root, in copy mode, in place, in `check` and in `restore`. A journal is checked in full before any file is restored. Three new tests cover these cases (38 in all), and the tests fail when the check is removed.
- CI: actions pinned to full commit SHAs, checkout without persisted credentials, job timeouts, and concurrency limits; workflow token remains read-only.
- Added CodeQL scanning of the Python code and the workflows, on every change and weekly.
- Added Dependabot version updates for GitHub Actions.
- SECURITY.md lists how the repository is protected.

## [1.1.0] - 2026-12-21

### Added
- README reorganised around why the research matters, a table of findings with evidence labels, four research tracks and the living-repository model.
- GOVERNANCE.md: how material enters, the disclosure gate, versioning, errata and release cadence.
- RESEARCH_AGENDA.md: open research questions by track, each linked to the paper that raised it.
- papers/README.md: index of papers by track with status lifecycle.
- docs/reading-guide.md: reading paths for agent builders, teams adopting AI coding agents, blockchain researchers and post-quantum engineers.

### Changed
- ROADMAP.md: next release renumbered 1.2 (target Q1 2027).

## [1.0.0] - 2026-12-21

### Added
- AR-1, Settlement for Autonomous Agents: design requirements and an agent-specific threat model (v1.0 preprint).
- AR-2, Breakage Testing: sabotage matrices for consensus code (v1.0 draft), with the `breakage-matrix` reference tool (35 tests).
- AR-3, Post-Quantum Keys for Long-Lived Autonomous Agents (v1.0 design note).
- AR-4, Defects in an Agent-Economy Blockchain: a taxonomy of 179 fixed incidents (v1.0 preprint), with `data/incidents/catalogue.csv` and `summarize.py`.
- RP-1, Compute-Denominated Money with In-Kind Redemption (working paper v1.0, LaTeX and PDF).
- Case studies CS-01 to CS-10.
- Methodology: evidence labels, reproducibility, review protocol. Glossary.
- Project files: licences, citation, contributing guide, code of conduct, security policy, roadmap, CI.
