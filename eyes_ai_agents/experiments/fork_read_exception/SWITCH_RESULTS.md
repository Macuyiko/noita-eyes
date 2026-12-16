# No isolated head disagreement anywhere in the 33-cell right word

The ordinary-head repair in [RESULTS.md](RESULTS.md) preserves the
update. If the sole unequal read instead makes just one panel trigger,
its two updates differ. The following argument reduces this apparently
different search to three positions.

* Before the discordant read each aligned label pair occupies the same
  slot across the two decks; equal updates preserve that relation.
  After the discordant tick any later pair must likewise occupy the
  same slot immediately after that tick. A pair seen with the **same
  partner on both sides** therefore needs a slot j with A[j]=G[j].
  For rotation +37 and this Mongean there is exactly one: j=15, both
  reading the old slot 52. Two such distinct pairs rule out the switch.
* The exceptional pair itself cannot have appeared earlier (that would
  force equal heads there at the discordant read). Nor can it recur
  later: the newly read trigger card lands in slot 41, but an ordinary
  read card lands in one of slots 47..82, and shared future moves cannot
  merge the two positions.
* At right offsets 5 and 6, the observed E5/W4 pairs **9/63** and **6/5**
  both span the tick, exceeding that one-slot capacity. At offsets 3
  and 4 the exceptional pair itself recurs. At offsets >=7 the observed
  seven-cell prefix is already impossible by N1187. This last inference
  is valid even if later states diverge: W4 after those first seven is
  unobserved in that test and can always be completed using the supplied
  E5 heads. Only offsets 0, 1 and 2 (W4 raw 68..70 inclusive) remain.

## The remaining three positions

At offset b enumerate the common flags before it, representing their
slot permutation by T. If U is the extra W4 move, the late relation in
the original seam slots becomes `U T Uw Ue^-1 T^-1`, where Uw and Ue
are the two different moves at b. Use that action for late pairs only.
The physical fitter enforces the actual earlier read windows, pairings
and the differing-mode read, not just this relative-map condition.

| Offset (raw W4) | Earlier common flag words | Which panel triggers | Complete Eyes cases | Fits |
|---|---:|---:|---:|---:|
| 0 (68) | 1 | 2 | 2 | 0 |
| 1 (69) | 2 | 2 | 4 | 0 |
| 2 (70) | 4 | 2 | 8 | 0 |

All fourteen full-grid cases finished, with no target caps. Each of the
28 matched physically generated controls returned a full, checked key.
The global rename reproduced all negative verdicts. The compiled search
is native, not a formally checked UNSAT certificate; the direct slot
identities, physical control replays and integrity checks are separate.

Together with the equal-head and unchanged-update tests, this rules out
**at most one** differing right head under this particular shared-reset
key model and exact left word. It does not show that two differences
suffice, that either named label is a separator, or that two characters
of historical plaintext differ. A different rule or weakened left ties
is a different experiment. There is no decode or suffix forecast here.

Commands: `uv run --no-project python -B switch.py` and `check.py` from
this directory. `switch.json` contains the geometric census, phase
conditions, hashes, positive keys and all grid receipts. The compiled
phase sources are generated from hash-pinned earlier implementations;
a pre-search compile-time name collision was fixed before this run.
