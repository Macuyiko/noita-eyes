# One epoch change by at most two transpositions

Model: an 83-cell wheel C in arbitrary order, input codes in one fixed support S,
arbitrary panel phases beta, nonzero constant step a, and one fixed visible-label
permutation T applied to outputs at raw time s onward. s is any integer62..68,
so both H5 W1[29:57)~E2[34:62) lie before it and both H3
E4[68:102)~W4[71:105) lie after it. T has transposition distance<=2.
Input codes need not be letters; no language/alphabet cap. Reversible decoding
from C/T/phases/time is required; input code -> C -> T is injective.

Additional strong hypothesis: S alone guarantees no adjacent equal outputs
for every allowed input pair within either epoch. Thus S has no pair differing
by a. This is NOT established by observed no-doubles. The two named isomorphs
are separately assumed equal input words; neither is observed plaintext.

N155 raw repeats at lag82/84 on labels47/48/11 imply every such label must be
moved by T: all three pairs cross every s62..68; if T fixes a label its equal
raw endpoints still force two support codes differing by +/-a. For distance<=2,
only a three-cycle on those3 labels (2orientations), or two disjoint swaps
on those3 plus one extra label (80*3=240) can remain. Identity/single swaps
are impossible by support size. Exhaust all242 candidates; do not pick one.

Conjugate the post-change H3 labels by T^-1. Then both maps must be translations
in one unknown bijective chart q. H5's nonzero displacement can be scaled to1;
enumerate all82 nonzero H3 displacements. This includes arbitrary panel phases
and constant clock steps. Build graph potential differences modulo83. Reject
only a direct inconsistent cycle or equal potentials for distinct labels in one
connected component. Surviving separate-component potentials are UNRESOLVED,
not a full injective chart or a working cipher. No packing/solver/language fit.
Record explicit short raw-edge cycle or same-component collision certificates.

Budget: exactly242*82=19844 deterministic graph tests for target and each of
four true affine-chart source cases, with original left-trace repetition
patterns and arbitrary shared labels, and four independent-permutation source
controls. Identical screening budget; no statistical significance. True keys
must survive (necessary encoding calibration, NOT unknown-key recovery).
All target1036cells loaded from data/corpus.json; zero-based/header-inclusive/
half-open. Target was fully exposed. No untouched holdout or key prediction.
Record all hashes and scopes. Old workspace unused, no native run or retries.
Independent checker re-sums each rejection certificate against transformed
raw edges; verifies every candidate/displacement covered, known-source retention,
the three lag observations, and the finite transposition-distance enumeration.
