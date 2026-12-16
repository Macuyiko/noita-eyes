# OMIT_PREV with a mismatch at the start of a rank-tied passage

The updated native solver keeps the full H5 and W1S rank equalities
while allowing the first physical slots to differ. It rules out
14 of 15 tested K=37 rules. This includes the stride-one three-pile
rule that previously capped under the same-slot premise. The stride-one
tail reversal capped after 45 seconds and again after 140 seconds,
at 149,338,112 nodes on the longer run. It remains unresolved.
The other rules completed with no matching replay.

The 15 recipes come from the N1212 trigger list at strides 1 and 37.
The stride-one faro 41 top case is removed by the same commutation
filter as in N1212. The query uses a common raw-1 deck, a trigger on
rank zero and the same body-tail projections. It checks all H5 and W1S
ranks on a physical replay. A returned key would require exact replay
through W1 body 95 and E2 body 61, with body-tail domains as additional
necessary conditions.

## Controls

Two arbitrary-deck controls have isomorphic output windows despite a
first-slot difference. The FARO82 control at stride 1 differs in H5.
The REV_TAIL control at stride 31 differs in W1S. The updated solver
returns the intended mismatch pattern in each case. Its returned
keys read 95/61 and 102/62 body symbols respectively. The stricter
same-slot mode gives a completed NO on both. The first control-generator
attempt with FARO82 stride 37 found no matching dirty fixture in the
seed budget. The chosen stride-one control has the intended behavior
and was used for all subsequent solver checks.

## Bounding the startup difference

Once two equal ranks read the same physical slot, the next omitted
slot is also the same. From then on, equal ranks continue to read the
same slots. We can bound the unmatched prefix using the observed label
repetitions before this synchronization. Both paths apply the same
slot permutation. Track anonymous card origins and reject any prefix
whose repetition pattern disagrees with either observed passage. The
first pair of unequal reads determines both omitted slots for the
following step. Thus the arbitrary preceding cards at entry can be
replaced by the first rank and which side uses its higher slot.

This local relaxation ignores preceding and following history and
permits independent label assignments at passage entry. Its completed
bounds are therefore safe maxima for a full common-reset trace.
All 30 rule-window bounds finish. They are independently recomputed
with literal deck permutations and were checked against a separate
exhaustive oracle on 30 tiny fixtures. The biggest bound is 10 cells
for H5 and 13 for W1S. Three stride-one settings have a bound of two
for both passages. They use Mongean, milk-a plus rotation, and
read-window reversal plus rotation.

## Three rules closed across every startup length

The two-cell mode recovers an independent Mongean control with
actual slot differences at both first H5 reads. Its returned deck
replays 98 W1 and 66 E2 body symbols, with those same two differences.
The one-cell mode completes with NO on this control.

| Stride-one trigger at width 37 | Eyes result with two-cell allowance | Native time |
|---|---|---:|
| Mongean | NO | 8.77 s |
| Milk-a plus rotation | NO | 21.38 s |
| Read-window reversal plus rotation | NO | 0.18 s |

For these exact recipes, the two-cell allowance covers every possible
startup difference under the H5 and W1S rank equalities. The other
rules can have longer local transients, even when their one-cell
searches completed.

The corpus and window choices were exposed. The native negatives
are completed searches under specified rule and alignment assumptions.
The audit checks source differences, output receipts and independent
physical replay of the positive keys. No historical key or plaintext
is identified.
