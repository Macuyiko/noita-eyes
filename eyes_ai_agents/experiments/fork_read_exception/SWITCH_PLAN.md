# Exhaust a single update-changing disagreement, without moving the alignment

New, separately frozen test after the ordinary repair and late-only tests
completed. Preserve common reset, all 33 left head ties, and the insertion.
Require exactly one unequal pair of right heads, all others equal, allowing
one zero and one nonzero. No other exception or plaintext likelihood.
This is not N1187's original equal-head model. All target data exposed.

For an isolated exceptional tick the pre- and post-mismatch maps are
each constant. A label kept with its old partner on both flanks must
occupy a slot where the two moves agree (one such slot, A[15]=G[15]=52).
A repeat of the exceptional pair before the tick would itself require
equal current heads. A repetition after requires the two emitted cards
to land in the same slot, impossible for trigger landing 41 versus an
ordinary landing 47..82. Check the literal equalities and both formulas.
An exception at right offset >=7 cannot repair the N1187 first-seven
contradiction, since all W4 reads after that fitted prefix were masked
and could be generated afresh from the supplied E5 heads. Hence on the
Eyes only offsets 0,1,2 require physical switched-mode search.

At each such offset b enumerate all 2^b common early *flags* and both
directions (14 phase cases altogether). Let T be the product of those
earlier moves and U the inserted W move. After the differing read, the
right-map change in seam coordinates is U T Uw Ue^-1 T^-1. Use this
permutation in the 18/15 cut join for the remaining edges. Constrain
both private histories, initial common opening, pre-switch reads,
different-mode heads, all subsequent right pairs, and physically replay
any returned key. No W4 or E5 suffix beyond the named windows. Native
12 workers/120s per phase case, stop on full physical key (not generic
compatibility). Complete native NO only if every private arm pair was
eliminated or processed. Save skipped/capped cases explicitly.

Two full-size control families (opposite inserted modes) at all three
sites, both mismatch directions, fresh planted flags before the switch.
Check every compiled phase word using physical plants, including the
previously unused early flag patterns. Run every phase case on a global
renaming at identical budget. Verify pins and physical trajectories in
separate Python code. Positive keys do not imply historical mechanism;
a negative tests only this one-disagreement common-fork conjunction.
