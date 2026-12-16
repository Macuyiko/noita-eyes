# Shifted readouts need aliased hidden states to explain the stutter

With distinct offsets, equal plaintext and equal eyes
identify the same hidden state. Reversing the common
updates then forces all earlier eyes in the aligned run
to agree. E1/W1 instead disagree at raw 33 through 36
and agree at 37 through 49. This is a direct obstruction
for both entry conventions and both source/arrival
readout timings, without requiring cyclic state motion.

The smallest repair duplicates one offset. The full
joint policy needs at least five different offsets by
N602, so it needs at least six hidden tags. Repeat-only
needs at least four different offsets and five tags.
For these minimum-size cases, the phase-only cyclic
model gives 51 replayed assignments out of 56 settings;
five are unknown. Every frozen assignment forces two
eyes to share a wheel coordinate. This excludes those
assignments, not all one-alias keys. The joint
phase-and-wheel solver found a compatible blind assignment
on a small synthetic fixture, but all five tested target
settings remain unknown. [The capability audit](CAPABILITY_RESULTS.md)
shows that the fixture does not identify predictive behavior;
generating-key recovery and a complete decoder were not established.

There is a separate stronger obstruction if the cipher
guarantees no adjacent identical eyes even when an
input is repeated. With exactly one alias pair, any
two successive equalities in the stutter keep both
distinct hidden states in that pair. The input between
those state reads permutes the pair. Repeating that
input from an observed pair state repeats the eye.
Thus a universal no-doubles guarantee excludes these
minimum-size one-alias models. The corpus's observed
lack of doubles does not establish that guarantee.

The plant phases and wheel equations replay, and each
frozen collision is checked by its linear combination.
The first wheel-check setup hit an import-name conflict;
the final run uses an isolated sparse eliminator. All
1036 corpus cells loaded and all target ties previously
exposed. Exact hashes and coordinates are in the receipts.
