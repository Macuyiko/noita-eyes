# N2172. One exceptional update for the four copies

Data previously seen. Raw zero-based, header inclusive. Use W1[i],
E2[i+5], W1[i+30], E2[i+40] for i in [32,57). Hypothesize
one input per column. No language, guard or small alphabet constraint.

## Lower bound

After the exceptional update, assume an ordinary position clock repeated
every five steps in both panels, with a common clock phase. W1 and E2 can
have arbitrary different decks. Express their card arrangements A,B at
a common reference time. Advancing a read by five ticks moves its origin
by a permutation F. The origins for column i are therefore a point X_i
and its powers 1,6,8 under F, using decks A,B,A,B in that order. In
particular, the distance between the decks is the Hamming distance
between A and B. One exceptional permutation differing from the ordinary
update in d destinations gives distance d, since identical subsequent
updates preserve this distance.

Each side sees 36 labels with 13 shared. Enumerate all 8192 subsets of
these 13 that could be at the same origin. Link equal labels within each
side and shared fixed labels across sides by their forced power offsets.
Propagate integer offsets. Every cycle error is a multiple of orbit
length, so equal offsets modulo the gcd of errors cannot carry distinct
labels within a side. For zero gcd check literal collisions.
240 masks pass this screen. Each shared unfixed label must move and
any different labels forced onto the same origin must both move.
This gives a lower bound of 11 for arbitrary F. No attainment claim here.

For a full 83-cycle only the 144 zero-error masks remain (the other
96 have gcd 15). Place each resulting component in every translation
modulo 83, fixing the first by rotation. Disallow same-side overlap.
Count in the union of mismatched slots every occurrence of an unfixed
shared label on either side, plus slots occupied by distinct labels
across sides. Different components cannot share a designated fixed
label. If a placement would restore a supposedly unfixed label it can
be counted conservatively as a mismatch in that branch because its
actual fixed set is separately enumerated. Forward prune when any
remaining component has no placement within budget. No placement at
13. At 14 there are 12 candidate masks, possibly including excess
masks, all fixing label 6. The earlier projection at 11 does not give
the true full-cycle optimum.

## Physical attainment

Use read positions 0..82. The ordinary update sets new[i]=old[i+50]
modulo 83, so five ticks advance the origin by one. This is equivalent
to rotation by one in a different numbering. One fixed input position
selects a second permutation instead. All panels use the same starting
deck. Choose the special read to occur at E2[25] only. In this gauge
A[0]=B[0]=69 and the triggering head is -25*50 mod 83. The exceptional
update sets new[i]=old[(inverseA(B[i+26*50])-25*50) mod 83].
This formula compiles a single static shuffle table. It has no time or
output test during replay. Five explicit keys attain distance 14,
replay all 1036 observations with just that trigger, and meet the 25
four-way ties plus all 47 N2171 ties. They use 82 or 83 distinct input
positions. The other panels' plaintexts are freely decoded and only
constrain accidental trigger avoidance. No explanation of no doubles.

## Flank check

Fit two arrangements to the 25 columns only, without using surrounding
data for trigger avoidance. Eight example minimum pairs suffice to
disprove consensus anywhere they disagree. For i in [27,32) and [57,62)
test every directional pair, excluding direct reuse of a training donor
in the same copy. Only E2[32] to W1[57] is unanimous. The prediction is
79 versus actual 28. This is a retrospective conditional test.

In fact let X_i be the W1 early origin. W1[33]=W1[67]=25 implies
X_33=F^6 X_37. E2[61]=E2[73]=77 gives F X_56=F^8 X_33.
Hence X_56=F^13 X_37. E2[32]=E2[77]=22 puts the origin of the
hypothetical column 27 at F^7 X_37. Consequently the third copy
would read F^13 X_37, giving W1[57]=W1[56]=79. This only uses
the input links W1[33]~E2[73], W1[67]~E2[77], W1[56]~E2[61],
and the tested E2[32]~W1[57]. It needs no minimum or full cycle.
The first three are hypotheses beyond the weak anchors.

Run uv run --no-project python -B experiments/entry_audit.py.
Adjacent JSON includes hashes, replay keys, 24 generated position
tests at true support and three global renamings checked at the same
13/14 budgets. These are implementation controls. No independent
statistical evidence for a trigger, its placement or a plaintext.
