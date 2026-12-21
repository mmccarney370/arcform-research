## What this changes

## Why

## Checklist
- [ ] New claims carry evidence labels ([M], [S], [P], [I]) and external citations are listed in the relevant `references.md` with URL and access date
- [ ] No details of unfixed vulnerabilities, secrets, hostnames or personal data
- [ ] `python3 scripts/check_links.py` passes
- [ ] Tool changes: `python3 -m unittest discover -s tests -t .` passes in `tools/breakage-matrix/`
- [ ] Dataset changes: `python3 data/incidents/summarize.py` runs
- [ ] Commits are signed off (DCO)
