# Can English prose identify an R3 key before the opening beam is lost?

**No Eyes key or plaintext.** In synthetic recovery, short-range repeats
could identify several *specific* rules without solving the starting deck.
That method earned a target evaluation. Its candidate did not transfer to
the reserve panels. This is evidence about a search method and a finite model
bank, not a proof for or against R3.

## Actual Eyes evaluation: return profiles, no key fitting

Train on Holmes. Given one of 16 concrete stride/space-trigger combinations,
the encrypted return sequence does not depend on the arbitrary initial deck.
At each body position from 26 onward, predict the distance to the nearest
equal symbol among the previous 24 (or no return) from the previous two
return codes. Compare the actual ciphertext with each profile on E1 through
E4 in engine order; freeze its winner before scoring W4/E5. This is a
retrospective split, not an unseen historical sample. The input alphabet
is exactly space then alphabetical a-z. The program bank, margins and gates
are in [RULE_PLAN.md](RULE_PLAN.md).

* Cross-book fixtures: true rule ranked first on 169/192; true stride on
  182/192. The simpler lag histogram ranked the rule first on **175/192**.
  The conditional scorer reached strong acceptance for 93 correct plants,
  one incorrect plant and 0/48 random-trigger negatives. No model was
  picked using the two wholly unspliced positive checks.
* Eyes training winner: stride 31, reciprocal after rotation, **2.05**
  natural-log units ahead of the runner-up and **1.59** ahead of the best
  random-trigger background (both gates required 3). On reserve it ranked
  **6/16**, scoring **2.66 below** the best background. No candidate passed.
* Same selection on all 32 N770 Euler controls: 14 also picked that rule on
  training; one met the strong-acceptance rule. Those controls preserve
  histograms, panel bigrams, protected copies and the selected anchor. No
  independence or significance claim. Failure of this screening criterion
  is not a mathematical exclusion; even some genuine plants did not pass.

## Does the stride signal survive an unknown letter order and trigger?

Separate frozen [test](STRIDE_PLAN.md), with 20 (width, unsigned-stride)
classes, 24 fresh key layouts per training profile, and two open-set
backgrounds. With 27 letters/space heads randomly placed in a 27- or 37-slot
window and a freshly shuffled space trigger, only **44/320** cross-book
plants recovered the class, **55/320** the unsigned stride, and **228/320**
the width. The broader clock-vs-background test accepted 82/320 clock plants
and 2/128 negatives. Both preregistered gates failed; no actual target
score was computed for this model. This experiment changes layout, trigger,
class spacing and width grid together; it does not isolate which change
costs the most accuracy.

## Blind arbitrary-deck plaintext recovery

The solver really expands two branches (E1/W2) with one partial initial
deck, separate physical frames and language histories. The right stride
and right trigger are *given*, not inferred. Rank uses only summed Holmes
character 4-gram likelihood, so no source-word oracle enters blind ranking.
Each cell binds an eye to an original deck slot. All counts below are **total
characters read across the two branches**; e.g. 18 means nine on each.

| Grimm plant | Ordinary million-beam loss | Seven-panel first-word guard loss | Seven-panel full-suffix pair projection loss | Supplied true first words |
|---|---:|---:|---:|---|
| 118301 | 18 | 6 (true extension rejected) | 18 | lost 20 |
| 118302 | 12 | 17 | 17 | capped at 64, true rank 166 |
| 118311 | 46 | 46 | 48 | lost 46 |
| 118312 | 8 | 8 (true extension rejected) | 8 | capped at 66, true rank 1 |

The billion-child budget was checked at generation boundaries; the two
oracle caps overshot by 1.34% and 0.18%. A capped true path is unresolved,
not recovered. All three widths and ranks are recorded. The first two
controls were previously exposed and the second two fresh. Two spliced
control sets contain nonwords in other panels' openings: the lexical guard
can reject their truth and those failures cannot be attributed to natural
English. The other two controls had all seven true first words in the
vocabulary. The oracle is intentionally privileged; it supplies 7–20
distinct root-slot bindings depending on the fixture.

The vocabulary-free lookahead examines **all 3,403 pairs of cards**. For
each pair compute exactly which initial slots can generate the required
observations if other cards are anonymous. A shared update must move both
cards; intersect distributions across seven full training panels. Reject a
beam binding if it contradicts any already-bound pair. Unlike a global
key, each pair can use different schedules. **92.6–94.4%** of slot pairs
survive in the four controls. That explains why the projection, despite
being an exact necessary check on each pair, buys little language depth.

We separately found **unmodified continuous Grimm passages** in which all
36 pairwise opening-divergence positions match the Eyes' under common
reset. Only two compatible pairs of branch prefixes were available in the
indexed central 80% at word boundaries; this is not evidence of a source.
The two fixtures used different prefix pairs. The unguarded and full-pair
beams both lost at **15 and 16** total characters respectively. Thus the
failure survives removal of both the nonword confound and the early-fork
mismatch. This does not test all possible multi-panel inference schemes.

## Interior phrases instead of opening guesses

Under a fixed action and letter layout each proposed phrase determines
its ciphertext *repetition pattern* even with an arbitrary deck at the
start of that phrase. We indexed every 12-, 16-, 24- and 32-character
Holmes fragment; a target window could be proposed only if exactly one
distinct phrase survived across both actions. A fixed tie-break picked
one candidate per panel. With the actual passages inside the index the
method recovered **18/18** primary phrases exactly, all length 32. On two
different-book controls it proposed a unique phrase on **18/18 panels and
got all 18 wrong**. In the four reserve panels there weren't any exact
24- or 32-character source fragments available; even reversed controls
produced apparently unique readings. This is why no readable fragment
from this procedure is offered as an Eyes crib.

## Reproduction and scope

From this directory run, in order, `uv run --no-project python -B` with
`run.py`, `suffix.py`, `natural.py`, `phrases.py`, `profiles.py`, `stride.py`
and `audit.py`. The native kernels use the pinned existing Docker image,
at most two CPUs. Plans for each stage were written before its evaluation.
Only the explicitly gated 16-rule test scored actual ciphertext. Other
target usage was its panel lengths, opening topology and previously
recorded metadata. All results use zero-based header-inclusive raw `[a:b)`
coordinates; body index zero is raw 1. Raw 0 is external by hypothesis.
The sole target corpus is `data/corpus.json`.

Receipts bind the exact inputs, generating keys/seeds, implementations and
code scores. Independent literal small-beam traces check the ordering and
guard; scalar slot propagation checks pair tables; true assigned slots are
verified for every card pair; global relabeling preserves the tested ranks.
The native return-profile histogram/probability paths were cross-checked
against physical Python deck replay and independent scoring. These checks
are not independent repeat experiments. `audit.json` hashes the six result
files and the audit script.
