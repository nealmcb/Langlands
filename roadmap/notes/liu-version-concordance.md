# Liu's paper across its three versions: what the numbers map onto

Built 2026-12-31 from `pdftotext -layout` extractions of all three versions, with the scripts in
`scripts/liu-versions/`; see "Reproducing any of this" below for how to make the extractions
yourself. Nothing published anywhere maps one version's numbering onto another's, so a task
numbered against one version cannot currently be checked against another.

## The restructuring is larger than a renumbering

| | Numbered results | of which "Theorem" |
|---|---:|---:|
| v1 (2,596 pp, 28 Dec) | 535 | **492** |
| v2 (396 pp, 29 Dec) | 219 | **21** |
| v3 (531 pp, 30 Dec) | 241 | **23** |

v1 labelled almost everything a Theorem. v2 rewrote the proof with an ordinary hierarchy: 73
Propositions, 67 Lemmas, 28 Set-ups, 12 Constructions and 21 Theorems. **So a roadmap built on
"the paper's 483 numbered theorems" is a roadmap of a document whose successor has 23.** This is
not a lag in numbering; the objects being numbered are different.

## What changed between v2 and v3

Of the numbered results, **196 appear in both v2 and v3, 45 are new in v3 and 23 are gone**. The
v3 note says it "fills in some skipped steps, mainly in Proposition 9.8 and Sections 15, 24 and
25". Taking those four in turn:

- **Proposition 9.8** — statement unchanged between v2 and v3; the same opening text to the
  character. So what was filled in is its proof, not what it claims. Section 9 did lose v2's
  Theorem 9.7.
- **Section 15** — **completely renumbered.** v2 had 12 numbered results there, v3 has 17, and
  **not one number is shared.** v3 inserts `Construction 15.1`, which shifts everything after it:
  v2's `Lemma 15.1` is v3's `Lemma 15.2`, v2's `Proposition 15.2` is v3's `Proposition 15.3`, and
  so on, with five additional results at the end. Anything citing a 15.x number must say which
  version it means.
- **Section 24** — identical numbering in both. Only proofs changed.
- **Section 25** — one insertion. v3 adds `Lemma 25.3`, so v2's `Proposition 25.3` becomes v3's
  `Proposition 25.4`, v2's `Example 25.4` becomes `Example 25.5`, v2's `Theorem 25.5` becomes v3's
  `Theorem 25.6` and v2's `Theorem 25.6` becomes v3's `Theorem 25.7`. Section 25 is where the main
  theorems are proved.

## Every roadmap entry against v3

`roadmap_v3_survival.py` takes every entry of `roadmap/theorems/` and asks whether its v1 number
still exists in v3 and still describes the same thing. The structural half of the answer needs no
text matching at all:

- v1 carries numbered results in sections **1 to 109** (48 distinct section numbers).
- v2 carries them in sections 1 to 27, v3 in sections **1 to 25**.
- The sections v1 has and v3 does not are **26 to 45, plus 58, 59 and 109**.
- **261 of the 483 roadmap entries — 54 per cent — are numbered in those sections.** They cannot
  refer to anything in v3, by section number alone.

That accounts for the milestones at the far end: of M6's 144 entries 130 are in vanished sections,
and M7 and M8 are 76 and 69 entries with no v3 counterpart at all.

For the 222 entries whose section v3 still has, comparing the roadmap's own title and summary
against the opening of the statement now carrying that number suggests 139 have been replaced by
something else, 75 are absent anyway, and 8 still match. **Treat those three figures as a
shortlist, not a verdict**: word overlap on watermark-filtered text is a weak signal, and a result
that was renamed as well as renumbered counts as replaced. The figure of 54 per cent does not
depend on any of that.

`roadmap-v3-survival.csv` beside this file has the per-entry verdicts with the overlap scores, so
a reader can sort by confidence and check the doubtful ones by hand.

## The citation graph

The roadmap records what each entry cites: 3,258 edges across the 483 entries. Taking as certainly
dead the 261 entries whose section v3 has no results in at all, and adding the six heaviest entries
checked against v3 by hand, then propagating along citations gives **378 of 483 entries, 78 per
cent, either dead or resting on something dead**.

**The six heaviest are all dead, and their numbers have been reused.** Each is a v1 Theorem about
exceptional groups in small characteristic — precisely what v2 discarded — and in each case v3
carries an unrelated result at the same number, which is the dangerous case, because looking a
number up silently returns the wrong thing:

| v1 entry | cited by | what v3 has at that number |
|---|---:|---|
| Theorem 9.7, Hecke eigenfamilies at a regular nilpotent | **128** | Proposition 9.7, on unitary parameters |
| Theorem 19.3, residual integral after the first-jet test | 53 | Construction 19.3, unrelated |
| Theorem 11.3, extreme jets and integral positions | 52 | Lemma 11.3, unrelated |
| Theorem 20.10, identity summand and perversity | 52 | nothing |
| Theorem 9.9, perverse exactness of restriction defects | 48 | Theorem 9.9, on quadratic extensions |
| Theorem 19.2, canonical parabolics and first jets | 46 | Lemma 19.2, unrelated |

One entry, Theorem 9.7, carries 128 dependents on its own.

**But the open milestones come out largely intact, which is the useful half.** Of the 46 entries in
M0, M1 and M2, **44 are untouched** by this count: they sit in sections v3 keeps and they do not
rest on anything certainly dead. The damage is concentrated where the README already said it was.

So the two halves of the problem are different in kind, and should not be conflated:

- **M3 to M8 have lost their mathematics.** Sections 26 to 45 are gone, the load-bearing theorems
  with them. No renumbering will recover these; v2 replaced the argument.
- **M0 to M2 have lost their numbering, not their mathematics.** The content of these entries looks
  to be in v3 still, but the numbers in the tasks point elsewhere. A contributor must find the
  result by its description rather than by its number, and the task text as written will mislead.

That second point is the one worth acting on, because those are the tasks currently open for work.

## What this means for the open tasks

`Deicyde/Langlands` fences off milestones M3 to M8 because they follow v1's proof for exceptional
groups in small characteristic. **The problem is not confined to M3–M8.** Checking the theorems
that the still-available M1 and M2 tasks ask someone to state:

- **#62, "Theorem 4.8 for reductive groups, on primes that divide the order"** — v1's Theorem 4.8
  is about a connected reductive group over an algebraically closed field of characteristic p.
  **There is no Theorem 4.8 in v2 or v3 at all.**
- **#63, "State Theorem 6.12 on derivatives of representations of GLₙ"** — v1's Theorem 6.12
  concerns
  Jacquet modules and derivatives over a nonarchimedean local field. **Absent
  from v2 and v3.**
- **#60, "State Theorem 3.1, the map of spherical Hecke algebras"** — the number survives but the
  content does not. v1's Theorem 3.1 is about input places and a twisted branching formula; v3's
  Theorem 3.1 is about a faithful representation of `G ⋊ Δ` and associated vector bundles. The
  task's own description matches v2 and v3's **Lemma 3.1**, on hyperspecial subgroups, not either
  Theorem 3.1.
- **#145, "State Theorem 3.2, automorphy of constituents of induced cuspidal representations"** —
  v1's Theorem 3.2 is exactly that, with a parabolic `P = MN` and Levi `M`. v3's Theorem 3.2 is
  about signs of roots and a free action of `N`. Same number, unrelated statement.
- **#61, "State Theorem 4.5, lifting local Galois representations"** — v1's Theorem 4.5 concerns
  arithmetic local lifting with finite wild image. v3 has no Theorem 4.5; it has a
  Lemma 4.5 about a Galois extension unramified on an open subset, which is a different claim.

So of the five available theorem-stating tasks, **two cite results that no longer exist and three
cite numbers whose content has been replaced**. A contributor who takes one of these and works
from v3, as the README now directs, will state something the task did not ask for; one who works
from v1 will state something the current proof may not use.

## Matching statements by their text

The numbering cannot say where a result went, so the tool also matches statements on their text,
by overlap of content words. The two directions behave completely differently, and the difference
is the finding.

**v2 to v3 can be concorded automatically.** 207 of v2's 219 numbered results find a partner at
overlap 0.5 or better: 189 keep their number, 18 moved, and 12 find nothing. The moves come out
exactly, most of them at overlap 1.00, and they recover the section 15 insertion in full:

| v2 | v3 |
|---|---|
| Lemma 15.1 | Lemma 15.2 |
| Proposition 15.2 | Proposition 15.3 |
| Lemma 15.3 | Lemma 15.7 |
| Proposition 15.4 | Proposition 15.8 |
| Construction 15.5 | Construction 15.9 |
| Proposition 15.6 | Proposition 15.10 |
| Construction 15.7 | Construction 15.12 |
| Lemma 15.8 | Lemma 15.13 |
| Proposition 15.11 | Proposition 15.16 |
| Proposition 15.12 | Proposition 15.17 |
| Proposition 25.3 | Proposition 25.4 |
| Example 25.4 | Example 25.5 |
| Theorem 25.5 | Theorem 25.6 |
| Theorem 25.6 | Theorem 25.7 |

One result changed kind as well as place: v2's `Construction 9.3` matches v3's
`Proposition 7.4` at 0.77. Note that the section 25 shift is by one place, not two: reading it off
the gaps in the numbering alone gives the wrong answer.

**v1 to v3 cannot.** Only 58 of v1's 535 results find any partner at the same floor, and the
matches are plainly spurious: nine different v1 theorems all match v3's `Set-up 22.4`, and another
five all match `Theorem 1.3`. The reason is structural. v1 states almost everything as a Theorem
with a descriptive title, so the openings share generic vocabulary and nothing else; v2 and v3
share a common phrasing because one is a revision of the other, while v1 is a different document
about the same mathematics.

**So the roadmap's v1 numbering cannot be migrated by a script.** Whoever migrates it has to read
v3 and decide, entry by entry, what each v1 entry was for and whether v3 still needs it. The
concordance helps only once the project is on v2 or later, where it works well.

## Matching the roadmap's own prose

The citation analysis says the M0 to M2 entries kept their mathematics and lost their numbering,
so each should still be somewhere in v3. Finding where is the migration. Two routes were tried and
neither works.

**Matching v1's extracted statements against v3's** fails, as the previous section sets out: 58 of
535, and spuriously.

**Matching the roadmap's own prose against v3's statements** looked more promising, because the
roadmap holds a title and a summary per entry written in clean language by readers of the paper,
not a watermark-mangled extraction. `scripts/liu-versions/match_roadmap_to_v3.py` tries it. Over
the 46 entries of M0 to M2 it returns **26 distinct targets for 46 queries**, with `Lemma 3.2`
claimed by eight of them and `Theorem 1.3` by seven. Those two are statements whose openings are
the ordinary furniture of the subject — a connected reductive group over a global field, a place
where something is unramified — so they overlap with almost any description in the area. Of the 17
entries that do get a clear leader, **not one points back at its own number**, which is consistent
with a genuine renumbering but equally consistent with noise.

The tool is kept, and now prints the collisions before any ranking, so that nobody mistakes the
ranking for an answer. Its value is the record that this route was tried and why it fails.

**So the migration cannot be automated from the text available.** The signal that would distinguish
one automorphic-forms statement from another is in the mathematics, not in the words of the
opening sentence, and no amount of tuning a word-overlap score will recover it. Whoever migrates
the roadmap has to read v3. The concordance is still worth having for v2 to v3, where it is
reliable, and the two negative results at least say where not to spend effort.

## What v3 rests on

Since the v1 structure cannot be carried over, the other way to help a project that wants to follow
v3 is to give it v3's own structure, which nobody has. `scripts/liu-versions/v3_citation_graph.py`
extracts it: it splits the text into the span belonging to each numbered result and records every
internal cross-reference inside that span, excluding bracketed citations of the literature.

v3 has **208 distinct numbered results and 937 internal citation edges**; 187 results cite
something and 199 are cited by something. Set these against v1's 483 entries and 3,258 edges and
two differences stand out.

**v3 is much flatter.** Its most-depended-on result has **39 dependents**, where v1's Theorem 9.7
had 128. There is no single load-bearing theorem in v3 of the kind v1 was built around.

**And what it rests on is notation, not theorems.** Of the twenty heaviest results, **nine are
Set-ups** — the paper's shared notational and hypothesis contexts — against six Lemmas, three
Propositions, one Definition and one Construction. No Theorem appears in the top twenty at all.
Twenty-eight Set-ups carry 255 of the 937 edges, 27 per cent of the structure from 13 per cent of
the results.

The heaviest, with their dependent counts:

| Result | Cited by |
|---|---:|
| Set-up 13.1 | 39 |
| Set-up 2.1 | 28 |
| Set-up 21.1 | 21 |
| Proposition 14.3 | 16 |
| Proposition 21.12 | 16 |
| Lemma 15.7 | 16 |
| Lemma 13.2 | 16 |
| Set-up 12.1 | 16 |
| Proposition 12.3 | 15 |
| Lemma 22.9 | 13 |

**What that implies for a formalization.** The first thing to put into Lean for v3 is not a theorem
but the Set-ups: a statement that inherits Set-up 13.1 cannot be written down until that context
exists, and 39 results inherit it. In Lean these are structures or `variable` blocks rather than
theorems, so they are definitions, which this project's rules require to be complete with no `sorry`
in data. Set-ups 13.1, 2.1, 21.1 and 12.1 together carry 104 of the 937 edges and would be the
natural first targets.

The usual caution applies: references inside displayed formulas, or split across a line by the
watermark, will be missed, and a reference in a section's prose rather than inside a numbered
statement is attributed to whichever result precedes it. The ranking survives that noise; an
individual edge does not.

## What the three heaviest Set-ups actually are

A count of dependents says which results are load-bearing but not what they carry, so the three
heaviest were read in v3 directly. They turn out to be three different ambient worlds, which is a
more useful thing to know than the counts.

- **Set-up 2.1** (28 dependents, p. 5) is the global arithmetic: a global function field of
  characteristic p with constant field F_q, the smooth projective curve whose closed points are the
  places, completions, rings of integers, uniformizers, residue cardinalities, the absolute Galois
group with the Weil group inside it and inertia at each place. It also fixes the two
  normalizations
  everything downstream inherits: **the degree map is normalized so that a geometric Frobenius at v
  has degree deg v**, and class field theory so that uniformizers correspond to geometric Frobenius
elements. That is exactly the convention this project's own statement review found reversed
  against
  `WeilGroup.degree`, which counts arithmetic Frobenius elements — so the convention that review
  caught by hand is pinned in the second most depended-on object of the paper.
- **Set-up 13.1** (39 dependents) is characteristic zero: a smooth connected projective curve over
  **C** of genus at least two with its canonical bundle, and a split, simple, simply connected,
  simply laced group with a pinning. This is the geometric Langlands context of Part 4, and nothing
  in it is arithmetic at all.
- **Set-up 21.1** (21 dependents) is Part 5: a curve over F_q, a non-empty open subset, a split
  simple simply connected group with a pinning, a finite group of pinned automorphisms with a
  surjection onto it from the fundamental group, and an explicit list of admissible types — **G2,
  F4, E7 or E8 with trivial automorphisms, E6 with trivial or C2, D4 with C3 or S3**.

**That last list matters, and it softens a conclusion drawn earlier in this note.** Those are
precisely the exceptional groups and the triality forms of D4 that milestones M3 to M8 were about.
So v3 has not abandoned that mathematics: it reorganized it into Part 5, sections 21 to 25, under
one shared Set-up, where v1 spread it across sections 26 to 45 as several hundred separately
numbered theorems. What M3 to M8 lost is v1's **decomposition** of the exceptional cases, not the
cases themselves. A migration of those milestones is therefore not hopeless, but it cannot proceed
entry by entry: the unit of work in v3 is a section of Part 5, not a theorem of v1.

**For a formalization** this means three contexts have to exist before much can be stated, and they
are of different kinds — an arithmetic one, a complex-geometric one, and an exceptional-type one
carrying a classification constraint. In Lean they are structures or `variable` blocks, so they are
definitions, which must be complete with no `sorry` in data.

## The table beside this note

`liu-version-numbers.csv` gives, for each of the 483 roadmap entries, the kinds of result carrying
that number in each version: for example `2.1` is a Definition, a Proposition and a Theorem in v1, a
Set-up in v2, and a Proposition and a Set-up in v3, while `9.13` is a Theorem in v1 and nothing
afterwards. An empty v3 column means version 3 has no result of that number at all, which is the
case for 336 of the 483.

It carries no statement text, only numbers and kinds, so it can live in the repository where the
cross-version table it came from cannot. It is what a version field per entry would be filled from.

## What would fix this cheaply

A single column in `roadmap/theorems/` recording, for each entry, which version it was read from.
Then the migration becomes mechanical rather than a judgement call per task, and a contributor can
see at a glance whether a task has been migrated. The tool here produces the cross-version table
that such a column would be filled from; `version-map.csv` beside this file has all 599 rows.

## Reproducing any of this

Every figure here comes from three scripts in `scripts/liu-versions/` and from text extracted from
the three PDFs. The PDFs are not in this repository and must not be: Liu's site forbids
reproducing its content, and each download is watermarked with the requester's address. Fetch them
yourself from https://jihaoliu.org/abs/2612.0205/ , one per version, then extract the text:

```
pdftotext -layout v1.pdf v1.txt      # and likewise v2, v3
```

The scripts take those `.txt` files, read them only as text, and never need the PDFs again. Name
each file so that `v1`, `v2` or `v3` appears in it, which is how the tool labels the versions.

- **The counts per version**, 535 and 219 and 241, and the split by kind:

  ```
  python3 -I liu_version_map.py v1.txt v2.txt v3.txt --kind Conjecture --limit 1
  ```

  The header it prints to stderr carries the counts; the `--kind` is only to keep the body short.

- **What changed between v2 and v3**, including the section 15 and 25 moves:

  ```
  python3 -I liu_version_map.py v2.txt v3.txt --concord v2 v3 --min 0.99
  ```

  At a floor of 0.99 it reports the nine moves that match exactly; lowering it to 0.5 adds the
  weaker ones and the count of 207 matched out of 219.

- **Every roadmap entry against v3**, the 54 per cent figure:

  ```
  python3 -I liu_version_map.py v1.txt v2.txt v3.txt --csv version-map.csv
  python3 -I roadmap_v3_survival.py --roadmap ../../roadmap/theorems --map version-map.csv
  ```

- **What v3 rests on**, the Set-up ranking:

  ```
  python3 -I v3_citation_graph.py v3.txt --top 20
  ```

- **Why the migration cannot be automated**, the collisions:

  ```
  python3 -I match_roadmap_to_v3.py --roadmap ../../roadmap/theorems --map version-map.csv \
      --milestone M1 --milestone M2
  ```

Any CSV these produce carries extracted statement text, so it stays out of the repository; the
`.gitignore` beside the scripts enforces that. Each script takes `-?` as well as `-h`.

## Method and its limits

The extraction reads `pdftotext -layout` output with the diagonal watermark filtered out, so page
numbers are unreliable and a statement's opening text may be lightly mangled. Matching is by kind
and number, and comparison of the opening of each statement; it does not read the mathematics. A
result that was renamed as well as renumbered will show as one dropped and one added.

