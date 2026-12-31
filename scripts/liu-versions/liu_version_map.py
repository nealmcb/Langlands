#!/usr/bin/env python3
"""List the numbered results of each version of Liu's function-field Langlands paper, and compare the numbering.

Purpose (31 December 2026): the roadmap is numbered against version 1, while the paper is at version 3. This says
which numbers each version has, and where a version 2 result sits in version 3.

A heading is a line that starts with a kind and a number, as in "Lemma 15.2." or "Theorem 1.1 (". Citations of the
literature wrap onto new lines and look similar ("[X, Theorem 3.1.3"), so a number with a third part, a number followed
by a bracketed item such as "3.2(1)", and anything inside an open square bracket are rejected.

What this establishes: which numbers exist. What it does not: whether a result of one version survives in another under
a different number, or whether two statements agree. --moves compares only the first words after each heading.

Input: the output of `pdftotext -layout` for each version. The paper's text is only read; nothing written contains it.

    liu_version_map.py --v1 v1.txt --v2 v2.txt --v3 v3.txt [--roadmap DIR] [--table OUT.csv] [--moves]
"""
import argparse
import collections
import csv
import difflib
import json
import re
from pathlib import Path

KINDS = ("Construction-Proposition|Definition-Proposition|Definition-Lemma|Theorem|Proposition|Lemma|Corollary|"
         "Conjecture|Definition|Remark|Set-up|Example|Construction|Claim|Question|Notation")
HEAD = re.compile(r"^[ \t]*(%s)[ \t]+(\d+\.\d+)(?:\.(?!\d)|[ \t]+\((?!\d+\)))" % KINDS, re.M)

# an open bracket holding a literature key such as "Laf18" or a number, not closed again before the end
CITATION = re.compile(r"\[(?:[A-Z][A-Za-z+]*\d{2}[a-z]?|BD|\d{1,3})\b[^\]]*\Z")


def key(number):
    return tuple(int(part) for part in number.split("."))


def headings(text):
    """Map (kind, number) to the position after its heading. Numbers must increase, by a section or a few results;
    this drops stray matches, such as a heading that the watermark has given an extra digit."""
    found, last = {}, (0, 0)
    for m in HEAD.finditer(text):
        before = text[max(0, m.start() - 400):m.start()]
        if CITATION.search(before):
            continue
        section, result = key(m.group(2))
        if (section == last[0] and last[1] < result <= last[1] + 3) or (section == last[0] + 1 and result <= 3):
            found[m.groups()] = m.end()
            last = (section, result)
    # the watermark splits this heading in versions 2 and 3; the text refers to it six times in each
    if ("Set-up", "7.1") in found and ("Proposition", "7.6") not in found:
        m = re.search(r"P\s*m\s*7\.6\. Notation", text)
        if m:
            found[("Proposition", "7.6")] = m.end()
    return found


def opening(text, position, count=30):
    return re.findall(r"[A-Za-z]{3,}", text[position:position + 1500])[:count]


def moves(texts, heads):
    """Version 2 results whose number changed in version 3, matched on kind and opening words, in order."""
    old = sorted(heads["v2"], key=lambda h: key(h[1]))
    new = sorted(heads["v3"], key=lambda h: key(h[1]))
    for head in old:
        words = opening(texts["v2"], heads["v2"][head])
        same_section = [h for h in new if h[0] == head[0] and key(h[1])[0] == key(head[1])[0]]
        scored = [(difflib.SequenceMatcher(None, words, opening(texts["v3"], heads["v3"][h]), False).ratio(), h)
                  for h in same_section]
        score, best = max(scored, default=(0, None))
        if best != head and dict((h, s) for s, h in scored).get(head, 0) < 0.6:
            yield head, best, score


def main():
    ap = argparse.ArgumentParser(description=__doc__, add_help=False,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-h", "-?", "--help", action="help", help="show this help message and exit")
    for v in ("v1", "v2", "v3"):
        ap.add_argument("--" + v, required=True, type=Path, help="extracted text of version " + v[1])
    ap.add_argument("--roadmap", type=Path, help="the roadmap/theorems directory")
    ap.add_argument("--table", type=Path, help="write kind and PDF page for each roadmap number (needs --roadmap)")
    ap.add_argument("--moves", action="store_true", help="list version 2 results renumbered in version 3")
    args = ap.parse_args()
    if args.table and not args.roadmap:
        ap.error("--table needs --roadmap")

    texts = {v: getattr(args, v).read_text(errors="replace") for v in ("v1", "v2", "v3")}
    heads = {v: headings(t) for v, t in texts.items()}
    for v, found in heads.items():
        kinds = collections.Counter(kind for kind, _ in found)
        sections = {key(number)[0] for _, number in found}
        print(f"{v}: {len(found)} results in sections {min(sections)} to {max(sections)}: "
              + ", ".join(f"{kind} {n}" for kind, n in kinds.most_common()))
    old, new = set(heads["v2"]), set(heads["v3"])
    print(f"v2 to v3, same kind and number: {len(old & new)}; "
          f"only in v2: {len(old - new)}; only in v3: {len(new - old)}")

    if args.moves:
        for (kind, number), best, score in moves(texts, heads):
            print(f"  {kind} {number} -> {best[1] if best else 'none'}  ({score:.2f})")

    if args.roadmap:
        entries = [e for f in sorted(args.roadmap.glob("*.json")) for e in json.loads(f.read_text())]
        carried = {v: collections.defaultdict(list) for v in heads}
        for v, found in heads.items():
            for kind, number in found:
                carried[v][number].append(kind)
        sections = {key(n)[0] for n in carried["v3"]}
        ids = [e["id"] for e in entries]
        print(f"roadmap: {len(ids)} entries; "
              f"a Theorem of version 1: {sum('Theorem' in carried['v1'][i] for i in ids)}; "
              f"section absent from version 3: {sum(key(i)[0] not in sections for i in ids)}; "
              f"number absent from version 3: {sum(not carried['v3'].get(i) for i in ids)}")
        if args.table:
            with args.table.open("w", newline="") as out:
                rows = csv.writer(out, lineterminator="\n")
                rows.writerow(["id", "milestone", "v1_page", "v2", "v2_page", "v3", "v3_page"])
                page = {v: {n: texts[v].count("\f", 0, position) + 1 for (_, n), position in found.items()}
                        for v, found in heads.items()}
                for e in sorted(entries, key=lambda e: key(e["id"])):
                    row = [e["id"], e.get("milestone", ""), page["v1"].get(e["id"], "")]
                    for v in ("v2", "v3"):
                        row += [" ".join(carried[v].get(e["id"], [])), page[v].get(e["id"], "")]
                    rows.writerow(row)


if __name__ == "__main__":
    main()
