#!/usr/bin/env python3
"""Extract version 3's own citation graph, and find what its proof actually rests on.

Why: the Deicyde/Langlands roadmap maps version 1's dependency structure — 483 entries and 3,258
citation edges — and its most-depended-on entry, Theorem 9.7 with 128 dependents, is absent from
version 3. Nobody has the equivalent picture of version 3, so nobody knows which of its results
are load-bearing. A formalization that wanted to follow version 3 would want to know what to
target first, and which results are leaves it can safely defer.

Method: split the text into the span belonging to each numbered result, then find every internal
cross-reference inside that span — a mention of another numbered result of this paper, as against
a bracketed citation of the literature, which is excluded. An edge runs from the result whose span
contains the mention to the result mentioned.

What this can and cannot establish: it counts mentions in the extracted text, so a reference inside
a displayed formula or split across a line break by the watermark may be missed, and a reference in
a section's prose rather than inside a numbered statement is attributed to whichever result precedes
it. The ranking of the heaviest results is robust to that noise; an individual edge is not.

Usage:
    v3_citation_graph.py TXT [--top 20] [--leaves] [--csv OUT] [-h | -? | --help]
"""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

KINDS = ("Theorem", "Proposition", "Lemma", "Corollary", "Conjecture", "Definition",
         "Remark", "Set-up", "Example", "Construction", "Question", "Notation")
HEAD = re.compile(r"^\s*(" + "|".join(KINDS) + r")\s+(\d+\.\d+[A-Za-z]?)\s*[.(]", re.M)
REF = re.compile(r"\b(?:" + "|".join(KINDS) + r"s?)\s+(\d+\.\d+)")
BRACKETED = re.compile(r"\[[^\]]{0,80}\]")
WM = re.compile(r"liuxiv|2612\.0205|Jihao|Request IP|Download UTC|Redistribut|prohibit|[\u4e00-\u9fff]")


def clean(text):
    return "\n".join(re.sub(r"\s{2,}", " ", WM.sub(" ", ln)) for ln in text.split("\n"))


def spans(text):
    """Each numbered result and the text that follows it, up to the next one."""
    heads = [(m.start(), m.group(1), m.group(2)) for m in HEAD.finditer(text)]
    out = []
    for i, (pos, kind, num) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        out.append((kind, num, text[pos:end]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], add_help=False)
    ap.add_argument("-h", "-?", "--help", action="help", help="show this help message and exit")
    ap.add_argument("text")
    ap.add_argument("--top", type=int, default=20, help="how many heaviest results to print")
    ap.add_argument("--leaves", action="store_true", help="also list results nothing cites")
    ap.add_argument("--csv")
    a = ap.parse_args(argv)

    body = clean(Path(a.text).read_text(errors="replace"))
    sp = spans(body)
    print("statement headings found: %d, of which distinct numbers: %d"
          % (len(sp), len({n for _k, n, _c in sp})), file=sys.stderr)

    first = {}                                  # a number may head more than one kind
    for kind, num, _ in sp:
        first.setdefault(num, kind)
    edges = defaultdict(set)
    for kind, num, chunk in sp:
        # drop bracketed references to the literature before looking for internal ones
        inner = BRACKETED.sub(" ", chunk)
        for tgt in REF.findall(inner):
            if tgt != num and tgt in first:
                edges[num].add(tgt)
    total = sum(len(v) for v in edges.values())
    cited = Counter()
    for src, tgts in edges.items():
        for t in tgts:
            cited[t] += 1
    print("internal citation edges: %d   results citing something: %d   results cited: %d"
          % (total, len(edges), len(cited)), file=sys.stderr)

    print("\n=== what version 3 rests on, by how many of its own results cite it")
    for num, n in cited.most_common(a.top):
        print("  %-6s %-12s cited by %3d" % (num, first.get(num, ""), n))

    if a.leaves:
        leaves = [num for _k, num, _c in sp if cited[num] == 0]
        print("\n=== cited by nothing (%d of %d)" % (len(leaves), len(sp)))
        print("  " + ", ".join(sorted(set(leaves), key=lambda x: [int(y) for y in x.split(".")]))[:1200])

    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["number", "kind", "cited_by_count", "cites"])
            # one row per distinct result: a number may head several spans, and counting each
            # of them separately inflates every share computed from this file
            for num in sorted(first, key=lambda x: [int(y) for y in x.split(".")]):
                w.writerow([num, first[num], cited[num], " ".join(sorted(edges.get(num, ())))])
        print("wrote %s" % a.csv, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
