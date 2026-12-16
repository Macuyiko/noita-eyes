# Two multipliers suffice, with a forced identity stretch

The N1072 obstruction excluded a fixed magnitude with optional sign
changes in the fixed linear readout, two-register model. This test covers
all nonzero multiplier pairs over GF(83) under the same five-copy,
equal-input hypothesis and arbitrary injective output chart.

The 13-cell tail uses W1[37:50), W1[67:80), E2[42:55), E2[77:90),
and E1[37:50). In every tick, E1 and the early W1 copy agree, and the
four full copies emit distinct values.
The earlier E1/W1 mismatch forces distinct states. Their difference
stays in the one-dimensional readout kernel throughout the tail.
Each internal update therefore scales all projected differences by
one nonzero multiplier.

## Exact tail solution space

Consider the 3,321 unordered pairs of distinct nonzero multipliers and
every binary 12-step profile for each. The observed tuple returns at
offset pairs (3,10), (5,8), and (7,11) force the product of the multipliers
along each interval to be 1. This leaves 1,792 pair/profile cases from 81
pairs, or 1,712 distinct profiles. The identity multiplier appears in
every surviving pair. For each profile, propagate each of the three
symbol difference equations relative to W1's early copy through the
graph of observed labels. Normalize the first difference to 1, solve
the cycle equations for the other two, and pack the resulting coordinates
of the connected components into a single injective chart.

Of the 1,712 profiles, 1,082 force a chart collision independently of
the initial differences. The other **630** all have explicit injective
charts on the tail. Every one has the following schedule:

- W1 raw [37:40) can contain either multiplier.
- W1 raw [40:48) uses multiplier 1 in all eight updates.
- W1 raw 48 uses the other multiplier.

Here an update is indexed by the ciphertext cell preceding it. The
nonidentity multiplier can be any of the 80 field values besides 1
and -1 in some compatible tail chart. This is an exact local schedule
constraint. In a model where the input selects the update, it also
requires the aligned input at raw 48 to differ from each input in
raw [40:48).

## Full local extension

The first attempted surviving geometry extends to every one of the
108 N1071 observations, including the three cells before the tail and
the seven later cells in the four full copies. Its two internal linear
updates are literally identity and diag(2,1). The latter occurs at
W1 raw 39 and 48. As in N1071, 23 distinct fitted inputs allow independent
additive terms and fitted updates outside the tail. The construction uses
free local entry states and one chart. A shared reset and the other
corpus cells were outside this feasibility test.

The exact budget was all pairs and all binary profiles. The chart
extension budget was 24 fixed candidates followed by 128 seed-1073
proposals at 0.5 seconds per distinct branch with 16 workers. It stopped
at the first branch. Two algebraic positive controls preserve the exact
tuple returns, and a separate 108-cell plant verifies the extension.
The independent audit rebuilds the entire profile enumeration using
direct modular products, rederives the 1,082 collisions by graph sweeps,
checks all 630 charts and replays all 108 extended observations.

The sole target is data/corpus.json, with all 1,036 cells loaded and these
previously examined slices selected. There was no held-out prediction.
Coordinates are zero-based, header-inclusive and half-open. Receipts pin
the corpus and sources and store every tail chart and the extended key.
