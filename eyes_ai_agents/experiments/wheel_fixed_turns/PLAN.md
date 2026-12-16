# Chart recovery conditioned on the wheel's directions

Keep the signed-wheel settings of N1195 that survived the independent gaps.
For a supplied plus/minus trace, compute its displacement before each read.
For each observed card, enumerate initial ranks that allow all its reads.
Each surviving rank asserts a set of bits in the shared head-to-sign table.
Require one rank for every card, distinct ranks, and consistent bit
requirements. This exact test can falsify a specific supplied trace.

Use the 26 previously exposed N1195 planted ciphers. Supply their true signs
only through the first two thirds of each panel, then fit the chart and
direction table without their true values. Check uniqueness of the observed
decoder separately from unconstrained ranks by blocking the fitted rank
assignment for seen labels. Evaluate the frozen key on the remaining cells
and on its predicted slots against the planted truth. Use 16 workers and
five seconds per conditioned solve. Independently validate literal resets,
feasible keys and the rank/sign encoding on exhaustive tiny cases.

On the Eyes, use every N1195 saved projection trace, with the same prefix
split and budget. The trace itself was obtained using the full exposed
ciphertext through repeat constraints. Rejection concerns that trace alone.
The sole target corpus is data/corpus.json. No language or isomorph equality
is assumed and no historical holdout is available.
