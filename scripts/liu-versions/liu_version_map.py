#!/usr/bin/env python3
"""Map the numbered results of Jihao Liu's function-field Langlands paper across its versions.

Why: the paper went v1 (2,596 pp, 28 Dec 2026) -> v2 (396 pp, 29 Dec) -> v3 (531 pp, 30 Dec),
and v2 was a different, shorter proof under a new title rather than a compression of v1. Work
downstream of the paper is numbered against whichever version its author read:
Deicyde/Langlands cites "Theorem 2.1 (page 4)", which is v1, and its roadmap maps all 483 of
v1's numbered results. Nothing published anywhere maps one version's numbering onto another's,
so nobody can tell whether a given task still refers to anything.

Written 2026-12-31 after claiming two tasks whose cited theorem sits on v1's page 887 — a page
that does not exist in v2 or v3.

What it does: extracts every numbered Theorem, Proposition, Lemma, Corollary, Conjecture,
Definition, Remark and Set-up from the text of each version, with its page and the opening of
its statement, then reports what each version has, what v3 added or dropped against v2, and
where a given number landed.

The PDFs are watermarked diagonally, which pdftotext interleaves with the body text, so a
filter strips the watermark's tokens before parsing.

With --concord it stops matching on numbers and matches on the text of the statements instead,
so a result of one version can be traced to wherever it now sits in another, or shown to have no
counterpart. This is the part that the numbering cannot give: between v1 and v3 the sections were
renumbered wholesale, so a v1 number tells you nothing about where its content went.

What the text matching can and cannot establish. It compares the opening of each statement, as
pdftotext gives it with the watermark filtered out, by overlap of content words. A high score is
good evidence that two entries are the same result; a low score is weak evidence of anything,
because the opening may be boilerplate ("Notation and conditions as in Set-up 7.1"), because the
watermark mangles characters, and because a result can be restated in different words. Treat the
output as a shortlist for a human, never as a verdict. It does not read the mathematics.

Usage:
    liu_version_map.py TXT [TXT ...] [--kind Theorem] [--number 9.8] [--csv OUT]
                            [--concord FROM TO] [--min 0.4] [--unmatched] [-h | -? | --help]

Each TXT is a pdftotext -layout extraction whose filename contains v1, v2 or v3.
"""
import argparse
import csv
import re
import sys
from collections import OrderedDict
from pathlib import Path

KINDS = ("Theorem", "Proposition", "Lemma", "Corollary", "Conjecture", "Definition",
         "Remark", "Set-up", "Example", "Construction", "Question", "Notation")
HEAD = re.compile(r"^\s*(" + "|".join(KINDS) + r")\s+(\d+\.\d+[A-Za-z]?)\s*[.(]", re.M)
PAGEBREAK = re.compile(r"^\s*(\d{1,4})\s*$|^\s*(\d{1,4})\s+JIHAO LIU\s*$|^\s*JIHAO LIU\s+(\d{1,4})\s*$", re.M)
# the diagonal watermark, which pdftotext mixes into the body a few characters at a time
WM = re.compile(r"liuxiv|2612\.0205|Jihao|Request IP|Download UTC|Redistribut|prohibit|[\u4e00-\u9fff]")


def clean(text: str) -> str:
    out = []
    for line in text.split("\n"):
        line = WM.sub(" ", line)
        out.append(re.sub(r"\s{2,}", " ", line))
    return "\n".join(out)


def page_at(text: str, pos: int) -> str:
    """The last page number printed before this position."""
    best = ""
    for m in PAGEBREAK.finditer(text, 0, pos):
        best = next(g for g in m.groups() if g) if any(m.groups()) else best
    return best


def parse(path: Path):
    raw = clean(path.read_text(errors="replace"))
    found = OrderedDict()
    for m in HEAD.finditer(raw):
        kind, num = m.group(1), m.group(2)
        tail = " ".join(raw[m.end(): m.end() + 320].split())
        key = (kind, num)
        if key not in found:                      # the first occurrence is the statement
            found[key] = {"page": page_at(raw, m.start()), "text": tail}
    return found


def version_of(path: Path) -> str:
    m = re.search(r"v([123])(?![0-9])", path.name)
    return "v" + m.group(1) if m else path.stem


STOP = set("the a an of and or to in on for with that this is are be by at from as it its let "
           "we there exists every all any such over under into which where when has have been "
           "then so thus hence also only same both each other others above below following".split())


def content(text):
    return {w for w in re.findall(r"[A-Za-z][A-Za-z-]{2,}", (text or "").lower()) if w not in STOP}


def similarity(a, b):
    """Overlap of content words, normalised by the smaller side so a short statement can match."""
    wa, wb = content(a), content(b)
    if len(wa) < 4 or len(wb) < 4:
        return 0.0
    return len(wa & wb) / min(len(wa), len(wb))


def concord(src, dst, floor):
    """Best partner in dst for each entry of src, by statement text. Returns pairs and orphans."""
    pairs, orphans = [], []
    dst_items = [(k, d["text"]) for k, d in dst.items()]
    for key, d in src.items():
        best, score = None, 0.0
        for k2, t2 in dst_items:
            sc = similarity(d["text"], t2)
            if sc > score:
                best, score = k2, sc
        if best and score >= floor:
            pairs.append((key, best, round(score, 2)))
        else:
            orphans.append((key, best, round(score, 2)))
    return pairs, orphans


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], add_help=False)
    ap.add_argument("-h", "-?", "--help", action="help", help="show this help message and exit")
    ap.add_argument("texts", nargs="+", help="pdftotext -layout extractions, named with v1/v2/v3")
    ap.add_argument("--kind", help="only this kind, e.g. Theorem")
    ap.add_argument("--number", help="only this number, e.g. 9.8, across every version")
    ap.add_argument("--csv", help="write the full cross-version table here")
    ap.add_argument("--concord", nargs=2, metavar=("FROM", "TO"),
                    help="match statements of one version onto another by text, ignoring numbers")
    ap.add_argument("--min", type=float, default=0.40, help="overlap a concordance pair must reach")
    ap.add_argument("--unmatched", action="store_true", help="with --concord, list what found no partner")
    ap.add_argument("--limit", type=int, default=25, help="how many rows to print (default 25)")
    a = ap.parse_args(argv)

    per = {}
    for t in a.texts:
        p = Path(t)
        per[version_of(p)] = parse(p)
    order = [v for v in ("v1", "v2", "v3") if v in per] + [v for v in per if v not in ("v1", "v2", "v3")]

    print("numbered results found:", file=sys.stderr)
    for v in order:
        kinds = {}
        for (k, _n) in per[v]:
            kinds[k] = kinds.get(k, 0) + 1
        top = ", ".join("%s %d" % (k, kinds[k]) for k in sorted(kinds, key=lambda x: -kinds[x])[:6])
        print("  %-4s %5d   (%s)" % (v, len(per[v]), top), file=sys.stderr)

    keys = []
    seen = set()
    for v in order:
        for key in per[v]:
            if key not in seen:
                seen.add(key)
                keys.append(key)
    if a.kind:
        keys = [k for k in keys if k[0] == a.kind]
    if a.number:
        keys = [k for k in keys if k[1] == a.number]

    if a.number or a.kind:
        for key in sorted(keys, key=lambda k: [int(x) for x in re.findall(r"\d+", k[1])]):
            print("\n=== %s %s" % key)
            for v in order:
                d = per[v].get(key)
                if d:
                    print("  %-4s p.%-4s %s" % (v, d["page"] or "?", d["text"][:150]))
                else:
                    print("  %-4s absent" % v)

    if a.concord:
        f, t = a.concord
        if f not in per or t not in per:
            print("have %s, asked for %s and %s" % (list(per), f, t), file=sys.stderr)
            return 2
        pairs, orphans = concord(per[f], per[t], a.min)
        same = [p for p in pairs if p[0][1] == p[1][1]]
        moved = [p for p in pairs if p[0][1] != p[1][1]]
        print("\n=== concordance %s -> %s, overlap at least %.2f" % (f, t, a.min), file=sys.stderr)
        print("  matched %d of %d: %d keep their number, %d moved; %d found no partner"
              % (len(pairs), len(per[f]), len(same), len(moved), len(orphans)), file=sys.stderr)
        for (k1, n1), (k2, n2), sc in sorted(moved, key=lambda p: -p[2])[:a.limit]:
            print("  %.2f  %s %s  ->  %s %s" % (sc, k1, n1, k2, n2))
        if a.unmatched:
            print("\n  no partner above the floor:")
            for (k1, n1), best, sc in sorted(orphans, key=lambda p: -p[2])[:a.limit]:
                hint = ("closest %s %s at %.2f" % (best[0], best[1], sc)) if best else "nothing close"
                print("  %s %-6s %s" % (k1, n1, hint))
        if a.csv:
            with open(a.csv, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["from_kind", "from_number", "to_kind", "to_number", "overlap", "verdict"])
                for (k1, n1), (k2, n2), sc in pairs:
                    w.writerow([k1, n1, k2, n2, sc, "same number" if n1 == n2 else "moved"])
                for (k1, n1), best, sc in orphans:
                    w.writerow([k1, n1, best[0] if best else "", best[1] if best else "", sc, "no partner"])
            print("wrote %s" % a.csv, file=sys.stderr)
        return 0

    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["kind", "number"] + ["%s_page" % v for v in order] + ["%s_text" % v for v in order])
            for key in keys:
                row = list(key)
                row += [(per[v].get(key) or {}).get("page", "") for v in order]
                row += [(per[v].get(key) or {}).get("text", "") for v in order]
                w.writerow(row)
        print("wrote %s" % a.csv, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
