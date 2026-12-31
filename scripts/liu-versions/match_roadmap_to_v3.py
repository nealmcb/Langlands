#!/usr/bin/env python3
"""Locate each surviving roadmap entry in version 3, using the roadmap's own prose as the query.

Why: matching version 1's extracted statements against version 3's finds nothing usable — 58 of
535, and spuriously, because version 1 states almost everything as a Theorem with a descriptive
title, so only generic vocabulary is shared. But the roadmap does not hold version 1's text. It
holds a title and a summary per entry, written in clean prose by readers of the paper. That is
far better matching material than a watermark-mangled PDF extraction, and it is what this tries.

The target is the 44 entries of milestones M0, M1 and M2 that the citation analysis left
untouched: those lost their numbering rather than their mathematics, so each should still be
somewhere in version 3, and a contributor needs to know where.

What this can and cannot establish, and in practice it could not: it scores overlap of content
words between a roadmap entry's title plus summary and the opening of each version 3 statement.
Run over the 46 entries of M0 to M2 it returns 26 distinct targets, with `Lemma 3.2` claimed by
eight of them and `Theorem 1.3` by seven. Those are statements whose openings are the ordinary
furniture of the subject — a connected reductive group over a global field, a place where
something is unramified — so they overlap with almost any description in the area. The method
therefore does not work either, and the tool now reports the collisions before any ranking so that
nobody reads the ranking as an answer. Keeping it is worth more than deleting it: it records that
this route was tried and why it fails.

Usage:
    match_roadmap_to_v3.py --roadmap DIR --map version-map.csv [--milestone M1] [--min 0.2]
                           [--csv OUT] [--limit 50] [-h | -? | --help]
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

STOP = set("the a an of and or to in on for with that this is are be by at from as it its let we "
           "there exists every all any such over under into which where when has have been then so "
           "thus hence also only same both each other others above below following given also one "
           "two first second its their them these those".split())


def content(text):
    return {w for w in re.findall(r"[A-Za-z][A-Za-z-]{2,}", (text or "").lower()) if w not in STOP}


def score(query, target):
    q, t = content(query), content(target)
    if len(q) < 5 or len(t) < 5:
        return 0.0
    return len(q & t) / min(len(q), len(t))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], add_help=False)
    ap.add_argument("-h", "-?", "--help", action="help", help="show this help message and exit")
    ap.add_argument("--roadmap", required=True)
    ap.add_argument("--map", required=True)
    ap.add_argument("--milestone", action="append", help="restrict to these milestones; repeatable")
    ap.add_argument("--min", type=float, default=0.20, help="floor for reporting a candidate")
    ap.add_argument("--csv")
    ap.add_argument("--limit", type=int, default=50)
    a = ap.parse_args(argv)

    v3 = [(r["kind"], r["number"], r["v3_text"]) for r in csv.DictReader(open(a.map)) if r["v3_text"]]
    entries = []
    for path in sorted(Path(a.roadmap).glob("*.json")):
        entries += json.loads(path.read_text())
    if a.milestone:
        entries = [e for e in entries if e.get("milestone") in a.milestone]

    rows = []
    for e in entries:
        query = (e.get("title") or "") + " " + (e.get("summary") or "")
        ranked = sorted(((score(query, t), k, n) for k, n, t in v3), reverse=True)
        top = ranked[0] if ranked else (0.0, "", "")
        runner = ranked[1] if len(ranked) > 1 else (0.0, "", "")
        rows.append({"id": e["id"], "milestone": e.get("milestone", ""),
                     "title": (e.get("title") or "")[:78],
                     "v3_kind": top[1], "v3_number": top[2], "score": round(top[0], 2),
                     "margin": round(top[0] - runner[0], 2),
                     "runner_up": "%s %s" % (runner[1], runner[2]) if runner[0] else ""})

    strong = [r for r in rows if r["score"] >= a.min and r["margin"] >= 0.05]
    weak = [r for r in rows if r not in strong]
    print("entries considered: %d   with a clear leader: %d   needing a human: %d"
          % (len(rows), len(strong), len(weak)), file=sys.stderr)
    same = [r for r in strong if r["v3_number"] == r["id"]]
    print("  of those with a leader, %d point back at the same number" % len(same), file=sys.stderr)

    # A target claimed by several queries is the signature of broad shared vocabulary rather than
    # of a real match, so say so loudly before printing any ranking.
    claims = {}
    for r in rows:
        if r["score"] > 0:
            claims.setdefault("%s %s" % (r["v3_kind"], r["v3_number"]), []).append(r["id"])
    repeats = {t: ids for t, ids in claims.items() if len(ids) > 1}
    print("  distinct targets: %d for %d queries" % (len(claims), len(rows)), file=sys.stderr)
    if repeats:
        worst = sorted(repeats.items(), key=lambda kv: -len(kv[1]))[:4]
        print("  WARNING: targets claimed by several queries, so the ranking is unreliable:",
              file=sys.stderr)
        for t, ids in worst:
            print("    %-20s claimed by %d: %s" % (t, len(ids), ", ".join(ids[:8])), file=sys.stderr)

    for r in sorted(strong, key=lambda r: -r["score"])[:a.limit]:
        flag = "same number" if r["v3_number"] == r["id"] else "MOVED"
        print("  %.2f (+%.2f) %-6s %-3s -> %s %-6s %-11s %s"
              % (r["score"], r["margin"], r["id"], r["milestone"], r["v3_kind"], r["v3_number"],
                 flag, r["title"][:52]))

    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("wrote %s" % a.csv, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
