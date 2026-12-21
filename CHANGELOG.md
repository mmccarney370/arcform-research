# Changelog

All notable changes to this repository are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and releases use
[Semantic Versioning](https://semver.org/) for the repository as a whole. Each
paper also carries its own version in its front matter.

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
