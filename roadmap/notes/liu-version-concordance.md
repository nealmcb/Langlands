# Which of the roadmap's numbers exist in version 3 of the paper

Written by an AI agent (Claude) working for Neal McBurnett, 31 December 2026. No human reader has checked it.

The roadmap is numbered against version 1 of [the paper](https://jihaoliu.org/abs/2612.0205/), which is now at
version 3. This note says which numbers survive. It does not say which mathematics survives.

## Result

| | Pages | Numbered results | Called Theorem | Sections |
|---|---:|---:|---:|---:|
| Version 1 | 2,596 | 483 | 483 | 45 |
| Version 2 | 396 | 204 | 11 | 25 |
| Version 3 | 531 | 212 | 11 | 25 |

The 483 results of version 1 are exactly the 483 entries of `roadmap/theorems/`. Of these entries,

* **261 (54 per cent) are in sections 26 to 45, which version 3 does not have**: 115 of the 144 in M6, all 76 in M7, 69
  of the 70 in M8, and one in M1;
* 64 more have a section in version 3 but no result with their number;
* 158 have a number that version 3 also uses. That is no evidence of a match: version 3 is a different proof, so the
  same number can carry an unrelated result.

For the five open tasks that ask for a numbered theorem of version 1, version 3 has:

| Task | Version 1 | At that number in version 3 |
|---|---|---|
| #60 | Theorem 3.1 | Lemma 3.1 |
| #145 | Theorem 3.2 | Lemma 3.2 |
| #61 | Theorem 4.5 | Lemma 4.5 |
| #62 | Theorem 4.8 | nothing |
| #63 | Theorem 6.12 | nothing |

`liu-version-numbers.csv` lists, for every entry, its page in version 1, and the kind and page of the result with that
number in versions 2 and 3. Add `--table FILE` to the command below to regenerate it.

## From version 2 to version 3

189 results keep their kind and number. The rest is confined to three sections.

* Section 2 gains Lemmas 2.8 and 2.9 at its end.
* Section 15 grows from 12 results to 17, and every one of the 12 moves:

  | Version 2 | 15.1 | 15.2 | 15.3 | 15.4 | 15.5 | 15.6 | 15.7 | 15.8 | 15.9 | 15.10 | 15.11 | 15.12 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Version 3 | 15.2 | 15.3 | 15.7 | 15.8 | 15.9 | 15.10 | 15.12 | 15.13 | 15.14 | 15.15 | 15.16 | 15.17 |

* Section 25 gains Lemma 25.3, so 25.3 to 25.6 become 25.4 to 25.7.

The pairs were matched on kind and opening words. Lemmas 15.9 and 15.10 match only weakly and are placed by their order.

## What this does not show

* Whether an entry's mathematics is still in version 3 under another number. That needs a reader.
* Whether a statement that kept its number also kept its wording.

## How to check it

Download the three PDFs, run `pdftotext -layout` on each, and then:

```bash
python3 scripts/liu-versions/liu_version_map.py --v1 v1.txt --v2 v2.txt --v3 v3.txt --roadmap roadmap/theorems --moves
```

The numbering found is complete in the sense that no section of any version has a gap. One heading, Proposition 7.6, is
broken by the watermark in versions 2 and 3 and is handled separately in the script.
