# Early fixed-map rules from the archived schedule failures

The archived failures compress to rules on at most four panels. Every
rule rules out its specified trigger pattern for **all** outside-window
landing slots at its width and stride. Two consequences of repeated use of
the trigger map give simpler, reusable rules. The bounded search still
found no complete candidate on the real panels or the physical controls.

## Smaller certificates

Two greedy deletion orders reduced the 58 archived certificates to 21
one-panel, 19 two-panel, nine three-panel and nine four-panel cores.
These are verified sufficient cores. The deletion procedure does not
establish globally minimum sizes. The one-panel rules can start with any
deck because the analysis discards every earlier flag and read. They
deduplicate to 14 placed rules after searching all matching repetition
patterns, including five placements of the same four-cell pattern.

## Two general rules

At equally spaced triggers with only ordinary moves in between, the
same positional permutation separates each pair of trigger reads. The
labels must follow a permutation orbit. `A B C B` cannot occur along that
orbit because B would have two distinct predecessors. This calculation
gives 2,570 minimal inconsistent trains over 59 gaps, independent of width,
stride and landing. Each rule constrains the hypothesized flags inside its
window. It does not require those cells to be triggers in the Eyes.

The E3 raw [7:21) certificate uses a related transport equality. Suppose
its only triggers are at raw 7, 11 and 15. The cards emitted at raw 7 and
11 land at the same slot after their respective triggers. Just before
the next triggers they occupy the same slot after three ordinary moves.
Thus the card emitted at raw 7 and read again at raw 12 sits at the same
head as the card emitted at raw 11 immediately after raw 15. The latter
card is read at raw 20, four ordinary rotations later. The two observed
ordinary heads must differ by `4s` modulo 83. Sixteen width-27 strides
make this impossible. None of the width-37 strides has disjoint windows
in this particular example. Across all 42 settings, the same calculation
gives 29,342 conditional setting-and-window rules.

## Online search

All 45 attempts hit the node or wall limit. The table compares the best
full-column prefix reached using only cohort checks with the best prefix
checked by shared-map propagation at its four-column checkpoints. The
checks differ in strength, so their depths are not a head-to-head recovery
score. The learned rules fired 1,024 times at width 37 and stride 46.
Neither the orbit rules nor the paired-return rules changed the recorded
peaks on the tested cases.

| Width / stride | Peak with cohort checks | Peak checked by online transport | Transport rejections |
|---|---:|---:|---:|
| 27 / 29 | 35 | 32 | 0 |
| 27 / 39 | 42 | 40 | 160 |
| 27 / 52 | 136 | 56 | 1,168 |
| 37 / 40 | 55 | 52 | 200 |
| 37 / 46 | 98 | 36 | 4,614 |

The 136-column search reached the end of the longest panel. Its local
cohort checks never produced a complete schedule with a common landing.
The four physical searches also capped with the true landing given and
without the schedules or keys. Their generating schedules pass the new
necessary tests. None of the five real parameter settings was excluded.

The [independent audit](audit.json) certified all 58 cores, the 14 local
placements, all 2,570 orbit clauses, all 29,342 paired-return rules and six
saved search rejections. It also checked 69,120 literal miniature keys and
verified that online transport did not lose a physically feasible small
schedule. All 1,036 Eyes cells were loaded and previously exposed. Raw zero
is external, and reported raw prefix depths include the named position.

Run `learn.py`, `local.py`, `search.py`, `orbit.py`, `returns.py` and
`audit.py` using `uv run --no-project python -B` from this directory. The
[search plan](PLAN.md), [local rule plan](LOCAL_PLAN.md), [orbit plan](ORBIT_PLAN.md)
and [return plan](RETURN_PLAN.md) state the frozen scopes. The run receipts
pin the inputs and code. The historical key and plaintext remain open.
