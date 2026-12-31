#!/usr/bin/env python3
"""Which of the Liu formalization roadmap's 483 v1 theorem entries survive into version 3?

Why: Deicyde/Langlands maps every numbered theorem of Liu's version 1, and its issues cite those
numbers. Version 2 rewrote the proof — 492 of v1's results are called "Theorem" against 21 of
v2's — and version 3 renumbered parts of it again. The project's README fences off milestones
M3 to M8 as following v1's proof, but spot checks showed the problem reaches M1 and M2 too: of
five available theorem-stating tasks, two cited results absent from v3 and three cited numbers
whose content had been replaced. This settles the question for every entry rather than five.

Method: for each roadmap entry, look its v1 number up in the cross-version table built by
liu_version_map.py, and compare the roadmap's own title and summary against the opening of the
statement carrying that number in each version, by word overlap. A roadmap entry is

  kept       the number exists in v3 and its text still matches the roadmap's description
  replaced   the number exists in v3 but describes something else
  gone       no result of that number in v3 at all

Word overlap is a weak signal and the watermark filtering leaves the extracted text lightly
mangled, so "replaced" means worth a human look, not proven wrong.

Usage:
    roadmap_v3_survival.py --roadmap DIR --map version-map.csv [--csv OUT]
                           [--milestone M1] [--show replaced] [-h | -? | --help]
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

STOP = set("the a an of and or to in on for with that this is are be by at from as it its "
           "let be we there exists every all any such over under into which".split())


def words(text):
    return {w for w in re.findall(r"[A-Za-z][A-Za-z-]{2,}", (text or "").lower()) if w not in STOP}


def overlap(a, b):
    wa, wb = words(a), words(b)
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / min(len(wa), len(wb))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], add_help=False)
    ap.add_argument("-h", "-?", "--help", action="help", help="show this help message and exit")
    ap.add_argument("--roadmap", required=True, help="the roadmap/theorems directory")
    ap.add_argument("--map", required=True, help="version-map.csv from liu_version_map.py")
    ap.add_argument("--csv", help="write the per-entry verdicts here")
    ap.add_argument("--milestone", help="only entries of this milestone")
    ap.add_argument("--show", choices=("kept", "replaced", "gone"), help="list entries of one verdict")
    ap.add_argument("--limit", type=int, default=25)
    a = ap.parse_args(argv)

    by_num = {}
    for r in csv.DictReader(open(a.map)):
        by_num.setdefault(r["number"], []).append(r)

    entries = []
    for path in sorted(Path(a.roadmap).glob("*.json")):
        entries += json.loads(path.read_text())

    verdicts = []
    for e in entries:
        if a.milestone and e.get("milestone") != a.milestone:
            continue
        desc = (e.get("title") or "") + " " + (e.get("summary") or "")
        cands = by_num.get(e["id"], [])
        best3, best3_txt, best1 = 0.0, "", 0.0
        for r in cands:
            if r["v3_text"]:
                o = overlap(desc, r["v3_text"])
                if o > best3:
                    best3, best3_txt = o, r["v3_text"]
            if r["v1_text"]:
                best1 = max(best1, overlap(desc, r["v1_text"]))
        has3 = any(r["v3_text"] for r in cands)
        if not has3:
            v = "gone"
        elif best3 >= 0.25 or best3 >= best1:
            v = "kept"
        else:
            v = "replaced"
        verdicts.append({"id": e["id"], "milestone": e.get("milestone", ""), "page": e.get("page", ""),
                         "title": (e.get("title") or "")[:90], "verdict": v,
                         "v1_overlap": round(best1, 2), "v3_overlap": round(best3, 2),
                         "v3_text": best3_txt[:160]})

    c = Counter(v["verdict"] for v in verdicts)
    print("roadmap entries examined: %d" % len(verdicts), file=sys.stderr)
    for k in ("kept", "replaced", "gone"):
        print("  %-9s %4d" % (k, c[k]), file=sys.stderr)
    bym = Counter((v["milestone"], v["verdict"]) for v in verdicts)
    print("\n  by milestone:", file=sys.stderr)
    for m in sorted({v["milestone"] for v in verdicts}):
        print("   %-4s kept %3d  replaced %3d  gone %3d"
              % (m, bym[(m, "kept")], bym[(m, "replaced")], bym[(m, "gone")]), file=sys.stderr)

    if a.show:
        for v in [x for x in verdicts if x["verdict"] == a.show][:a.limit]:
            print("  %-6s %-4s p.%-4s %s" % (v["id"], v["milestone"], v["page"], v["title"]))
            if v["v3_text"]:
                print("        v3: %s" % v["v3_text"][:120])

    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(verdicts[0].keys()))
            w.writeheader()
            w.writerows(verdicts)
        print("wrote %s" % a.csv, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
