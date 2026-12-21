#!/usr/bin/env python3
"""Summarise the Apeiron incident catalogue (catalogue.csv).

Prints every table used in paper AR-4 ("Defects in an Agent-Economy Blockchain").
Standard library only.

Usage:
    python3 summarize.py                 # Markdown tables
    python3 summarize.py --mermaid       # also print the Mermaid chart blocks
    python3 summarize.py --csv path.csv  # read another copy of the catalogue
"""
import argparse
import csv
import os
import sys
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))

SEVERITIES = ["critical", "high", "medium", "low"]

# Defect classes grouped into families (see catalogue.schema.md).
FAMILIES = OrderedDict([
    ("Authority and consent", ["AUTHZ", "CONSENT", "LIMIT", "BOUND"]),
    ("Verification and cryptography", ["VERIFY", "CRYPTO", "SAFETY"]),
    ("Economic mechanism", ["ECON", "SELFDEAL"]),
    ("State integrity", ["CONSERVE", "ROLLBACK", "IDCOLL", "LIFECYCLE", "PERSIST"]),
    ("Determinism and arithmetic", ["DETERM", "DIVERGE", "OVERFLOW", "UNIT"]),
    ("Liveness and resources", ["LIVENESS", "RESOURCE"]),
    ("Interfaces and dead code", ["OBSERVE", "DRIFT", "DEADPATH"]),
    ("Secrets and supply chain", ["SECRET", "SUPPLY"]),
    ("Test and CI defects", ["TESTDEF"]),
])
CLASS_TO_FAMILY = {c: f for f, cs in FAMILIES.items() for c in cs}

# Detection methods grouped by how the defect came to light.
DETECTION_FAMILY = OrderedDict([
    ("Reading code", ["code-review", "audit", "design-review", "external-review", "building"]),
    ("Running tests", ["test", "e2e-test", "suite-failure"]),
    ("Running the system", ["live-run", "operator"]),
    ("Sabotage run", ["sabotage"]),
])
DET_TO_FAMILY = {d: f for f, ds in DETECTION_FAMILY.items() for d in ds}

REQUIRED = ["id", "title", "date", "component", "defect_class", "severity",
            "severity_basis", "agent_specific", "detected_by",
            "rules_version_fixed", "has_sabotage_matrix"]


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    missing = [c for c in REQUIRED if rows and c not in rows[0]]
    if missing:
        sys.exit("catalogue is missing columns: %s" % ", ".join(missing))
    ids = Counter(r["id"] for r in rows)
    dup = [i for i, n in ids.items() if n > 1]
    if dup:
        sys.exit("duplicate ids: %s" % ", ".join(dup))
    for r in rows:
        if r["defect_class"] not in CLASS_TO_FAMILY:
            sys.exit("unknown defect_class %r in %s" % (r["defect_class"], r["id"]))
        if r["detected_by"] not in DET_TO_FAMILY:
            sys.exit("unknown detected_by %r in %s" % (r["detected_by"], r["id"]))
        if r["severity"] not in SEVERITIES:
            sys.exit("unknown severity %r in %s" % (r["severity"], r["id"]))
    return rows


def pct(n, d):
    return "%.1f%%" % (100.0 * n / d) if d else "-"


def _numeric(v):
    v = str(v).rstrip("%")
    try:
        float(v)
        return True
    except ValueError:
        return v == "-"


def table(headers, body):
    """Render a Markdown table; numeric columns are right-aligned."""
    align = []
    for i in range(len(headers)):
        col = [row[i] for row in body]
        align.append("---:" if col and all(_numeric(c) for c in col) else "---")
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(align) + "|"]
    for row in body:
        out.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(out)


def sev_counts(rows):
    c = Counter(r["severity"] for r in rows)
    return [c.get(s, 0) for s in SEVERITIES]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv", default=os.path.join(HERE, "catalogue.csv"))
    ap.add_argument("--mermaid", action="store_true", help="also print Mermaid chart blocks")
    a = ap.parse_args()
    rows = load(a.csv)
    n = len(rows)

    # T1 overview
    print("## T1. Overview\n")
    rules = [r for r in rows if r["rules_version_fixed"] != "none"]
    body = [
        ["Incidents in the catalogue", n, "100.0%"],
        ["Fixed by a consensus-rules change", len(rules), pct(len(rules), n)],
        ["Fixed without a rules change (node, client, tests)", n - len(rules), pct(n - len(rules), n)],
        ["With a sabotage (mutation) matrix", sum(r["has_sabotage_matrix"] == "yes" for r in rows),
         pct(sum(r["has_sabotage_matrix"] == "yes" for r in rows), n)],
        ["Agent-specific", sum(r["agent_specific"] == "yes" for r in rows),
         pct(sum(r["agent_specific"] == "yes" for r in rows), n)],
        ["Severity stated in the report", sum(r["severity_basis"] == "stated" for r in rows),
         pct(sum(r["severity_basis"] == "stated" for r in rows), n)],
    ]
    for s, k in zip(SEVERITIES, sev_counts(rows)):
        body.append(["Severity " + s, k, pct(k, n)])
    dates = sorted(r["date"] for r in rows)
    body.append(["First and last report date", "%s to %s" % (dates[0], dates[-1]), ""])
    print(table(["Measure", "Count", "Share"], body))

    # T2 by component
    print("\n## T2. Incidents by component\n")
    comps = Counter(r["component"] for r in rows)
    body = []
    for comp, k in comps.most_common():
        sub = [r for r in rows if r["component"] == comp]
        sc = sev_counts(sub)
        body.append([comp, k, pct(k, n), sc[0] + sc[1],
                     sum(r["agent_specific"] == "yes" for r in sub)])
    print(table(["Component", "Incidents", "Share", "Critical or high", "Agent-specific"], body))

    # T3 by defect class
    print("\n## T3. Incidents by defect class\n")
    body = []
    for fam, classes in FAMILIES.items():
        for c in classes:
            sub = [r for r in rows if r["defect_class"] == c]
            if not sub:
                continue
            sc = sev_counts(sub)
            body.append([c, fam, len(sub), pct(len(sub), n), sc[0] + sc[1],
                         sum(r["agent_specific"] == "yes" for r in sub)])
    body.sort(key=lambda x: -x[2])
    print(table(["Class", "Family", "Incidents", "Share", "Critical or high", "Agent-specific"], body))

    # T4 by family
    print("\n## T4. Incidents by defect family\n")
    body = []
    for fam, classes in FAMILIES.items():
        sub = [r for r in rows if r["defect_class"] in classes]
        sc = sev_counts(sub)
        body.append([fam, len(sub), pct(len(sub), n)] + sc)
    print(table(["Family", "Incidents", "Share"] + SEVERITIES, body))

    # T5 detection method x severity
    print("\n## T5. How defects were detected (method by severity)\n")
    dets = Counter(r["detected_by"] for r in rows)
    body = []
    for d, k in dets.most_common():
        sub = [r for r in rows if r["detected_by"] == d]
        body.append([d, DET_TO_FAMILY[d], k, pct(k, n)] + sev_counts(sub))
    print(table(["Detected by", "Family", "Incidents", "Share"] + SEVERITIES, body))

    # T6 detection family
    print("\n## T6. Detection family: tests against reading and running\n")
    body = []
    for fam, ds in DETECTION_FAMILY.items():
        sub = [r for r in rows if r["detected_by"] in ds]
        sc = sev_counts(sub)
        body.append([fam, len(sub), pct(len(sub), n), sc[0] + sc[1],
                     pct(sc[0] + sc[1], len(sub)) if sub else "-"])
    print(table(["Detection family", "Incidents", "Share", "Critical or high",
                 "Critical or high, share of family"], body))

    # T7 agent-specific
    print("\n## T7. Agent-specific incidents by class\n")
    ag = [r for r in rows if r["agent_specific"] == "yes"]
    c = Counter(r["defect_class"] for r in ag)
    body = []
    for cls, k in c.most_common():
        tot = sum(r["defect_class"] == cls for r in rows)
        body.append([cls, CLASS_TO_FAMILY[cls], k, tot, pct(k, tot)])
    print(table(["Class", "Family", "Agent-specific", "All in class", "Agent-specific share"], body))
    body = []
    for comp, k in Counter(r["component"] for r in ag).most_common():
        body.append([comp, k, pct(k, len(ag))])
    print("\nAgent-specific incidents by component (n = %d):\n" % len(ag))
    print(table(["Component", "Incidents", "Share of agent-specific"], body))

    # T8 sabotage coverage
    print("\n## T8. Sabotage-matrix coverage by severity and by fix type\n")
    body = []
    for s in SEVERITIES:
        sub = [r for r in rows if r["severity"] == s]
        k = sum(r["has_sabotage_matrix"] == "yes" for r in sub)
        body.append([s, len(sub), k, pct(k, len(sub))])
    for label, sub in [("rules change", rules),
                       ("no rules change", [r for r in rows if r["rules_version_fixed"] == "none"])]:
        k = sum(r["has_sabotage_matrix"] == "yes" for r in sub)
        body.append([label, len(sub), k, pct(k, len(sub))])
    print(table(["Group", "Incidents", "With matrix", "Share"], body))

    # T9 timeline
    print("\n## T9. Reports by week (ISO week of the report date)\n")
    import datetime
    weeks = Counter()
    crit = Counter()
    for r in rows:
        y, m, d = (int(x) for x in r["date"].split("-"))
        iy, iw, _ = datetime.date(y, m, d).isocalendar()
        key = "%d-W%02d" % (iy, iw)
        weeks[key] += 1
        if r["severity"] in ("critical", "high"):
            crit[key] += 1
    body = [[w, weeks[w], crit[w]] for w in sorted(weeks)]
    print(table(["Week", "Incidents", "Critical or high"], body))

    # T10 critical incidents list
    print("\n## T10. Critical incidents\n")
    body = [[r["id"], r["date"], r["component"], r["defect_class"], r["severity_basis"],
             r["detected_by"], r["rules_version_fixed"]]
            for r in rows if r["severity"] == "critical"]
    print(table(["Id", "Date", "Component", "Class", "Severity basis", "Detected by", "Rules fixed"], body))

    if a.mermaid:
        print("\n## Mermaid blocks\n")
        print("```mermaid\npie showData title Incidents by defect family (n = %d)" % n)
        for fam, classes in FAMILIES.items():
            k = sum(r["defect_class"] in classes for r in rows)
            print('    "%s" : %d' % (fam, k))
        print("```\n")
        labels = list(DETECTION_FAMILY)
        vals = [sum(r["detected_by"] in DETECTION_FAMILY[f] for r in rows) for f in labels]
        print("```mermaid\nxychart-beta\n    title \"Incidents by detection family\"")
        print("    x-axis [%s]" % ", ".join('"%s"' % l for l in labels))
        print("    y-axis \"Incidents\" 0 --> %d" % (max(vals) + 10))
        print("    bar [%s]\n```\n" % ", ".join(str(v) for v in vals))
        comps = Counter(r["component"] for r in rows).most_common()
        print("```mermaid\nxychart-beta\n    title \"Incidents by component\"")
        print("    x-axis [%s]" % ", ".join('"%s"' % c for c, _ in comps))
        print("    y-axis \"Incidents\" 0 --> %d" % (comps[0][1] + 5))
        print("    bar [%s]\n```" % ", ".join(str(k) for _, k in comps))


if __name__ == "__main__":
    main()
