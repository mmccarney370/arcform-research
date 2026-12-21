# Security policy

## Scope

This repository contains research documents, a dataset and a small testing tool.
Security reports are welcome about:

- **The Apeiron protocol and implementation** that the papers describe, including
  any way to break a guarantee the papers claim (key handling, spend limits,
  payment channels, consensus, execution, post-quantum signatures).
- **The `breakage-matrix` tool** in `tools/` (for example, a manifest that makes
  it write outside its working copy, or fail to restore a file).
- **Anything published here that should not be**, such as a detail that would
  help someone exploit an unfixed defect.

## How to report

**Please do not open a public issue for a security problem.**

Use GitHub's private vulnerability reporting on this repository
(**Security → Report a vulnerability**), or write to the security contact below.
Include what you found, how to reproduce it, the commit or document version, and
your assessment of impact.

## What to expect

| Step | Target |
|---|---|
| Acknowledgement | within 3 business days |
| Initial assessment and severity | within 10 business days |
| Fix or mitigation plan | agreed with you, normally within 90 days |
| Public write-up | after the fix lands, crediting you unless you prefer otherwise |

## Disclosure policy used in this repository

The project writes an engineering report for every defect it finds. A defect is
described here only after its fix is in the Apeiron main branch. Findings whose
fixes have not landed are withheld, and only their number is reported. The same
rule applies to anything you report to us.

Apeiron is pre-production. It has had no external security audit, runs no public
network, and must not be trusted with value.

## How the repository is protected

| Measure | Status |
|---|---|
| CI and CodeQL workflows run with read-only tokens by default; only the CodeQL upload step may write security events | in the workflow files |
| Every GitHub Action is pinned to a full commit SHA, and Dependabot proposes updates weekly | `.github/dependabot.yml` |
| CodeQL scans the Python code and the workflows on every change and weekly | `.github/workflows/codeql.yml` |
| The `breakage-matrix` tool has no third-party dependencies and confines every file it edits or restores to the project root | [tool README](tools/breakage-matrix/README.md#security-model) |
| Private vulnerability reporting, Dependabot alerts and security updates, and secret scanning with push protection | repository settings, managed by the maintainer |

## Contacts

| Purpose | Contact |
|---|---|
| Security reports | GitHub private vulnerability reporting on this repository |
| Code of Conduct reports | The maintainers, through the contact address on the Arcform LLC GitHub profile |
