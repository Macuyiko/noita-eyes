# Physical step-ratio recovery through logarithms of adjacent gaps

The physical model recovered a unique completion when eight
ranks were withheld. It timed out when both the chart and
meaning table were unknown. With the generating homophone
table supplied, a separate linear-congruence model recovered
all 83 ranks in 11.57 seconds and decoded all 226 reserve
characters. This separates recovery of the rank chart given
the meaning table from the joint recovery problem.

## Exact physical constraints

For the step ratio, let q be the bijective chart from raw eyes
to ranks modulo 83. Give every unordered pair observed next to
each other in training one oriented, nonzero gap
q(high)−q(low) mod 83. Its log to base 2 is an integer modulo 82.
Reversing the orientation adds 41. Since adjacent raw doubles
are absent, the log exists. The log of the ratio of successive
gaps is the difference of those two oriented logs. One static
homophone table maps every such code to its assigned character.

The codebook-unknown model has shared finite-field rank
differences, log lookups and modular linear difference
constraints. The two anchor ranks 0 and 1 fix the affine gauge.
There is no relaxed per-window rank assignment. The independent
audit checks all 26,896 combinations of orientations and log
values against literal modular division.

For the known-table diagnostic, each training character gives a
small list of allowable step ratios. Each choice r is equivalent
to the linear congruence q(c)+r*q(a)−(r+1)*q(b)=0 mod 83.
This avoids the logarithm variables entirely because the
code-to-letter ambiguity is supplied. The gauge stays the same.

## Recovery controls

All four runs use the N1142 arbitrary-chart plant, with known
source characters from raw [4:n) in the first seven panels.
W4 and E5 remain outside the model. For the log runs, the
reserve is decoded with the chart and only the code assignments
actually used in training. The known-table diagnostic uses the
supplied table. No Eyes source offsets or isomorph equality
hypotheses enter these fits.

| Run | Premise | Active search began | Result |
|---|---|---:|---|
| Fixed chart | All generating ranks supplied | 0.04 s | Exact replay, 226/226 reserve |
| Eight withheld | Ranks of labels 0–74 supplied | 0.06 s | Exact chart, 226/226 reserve |
| Blind | Affine gauge only, both tables unknown | 16.69 s | UNKNOWN at 92.01 s |
| Known meaning table | Affine gauge and generating table | 6.51 s | Exact chart, 226/226 reserve in 11.57 s |

All runs used 16 workers. The blind run performed 727,065
branches after entering search. An independent literal
enumeration of the eight withheld ranks checks all viable
prefixes and gives the generating chart as the sole completion.
It visits 37 prefix nodes out of a possible 8! full assignments
by rejecting contradictions whenever a triple becomes known.

The two successful recovery settings supply substantial
generating information. The known-table test also changes the
encoding, so the timing difference is a diagnostic rather than
an isolated runtime comparison. The blind gate did not recover
the chart, and the exact model was not run on the Eyes offsets.
This is a solver capability result and leaves the source
hypotheses unresolved.

The experiment loads all nine panels from the sole
`data/corpus.json` for the target shape. All Eyes and plant
source windows were previously examined. Raw coordinates are
zero-based, header-inclusive and half-open. Inputs, model
receipts, charts, and native logs are hash-pinned.
