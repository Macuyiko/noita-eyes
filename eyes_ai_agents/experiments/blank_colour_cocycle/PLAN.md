# N717: balanced colour quotient beyond regular blank translations

Frozen2026-11-13 before evaluation. New scope proof on existing N632evidence,
not an independent signal or a repeat key search. N632explicitly did not cover
state-dependent movement. Consider83distincttiles+blank on84positions with a
balanced fixed2colouring(42/42), one emitted tile swapped with blank per input,
common initial board. Allow arbitrary additional hidden state and nonregular,
noncommuting movement. Only require the blank's colour change to be a fixed bit
of the input symbol, independent of that hidden state. Independent initial hidden
state values are permitted; independent initial tile boards are not.

Then two equal inputs have equal blank colour differences. Ciphertext determines
the same symbolic initial-token edges as N632, so its F2rows and42colour capacity
apply. Rebuild from sole full1036data/corpus.json. Verify literal matrix agreement
with frozen N632for all payload offsets0/1/2, with3or4trimmed word hypotheses.
Retain explicit XOR row-combination certificates for43distinct tokens forced
the same colour, sufficient to exceed42. No new word equality/crib is assumed.

Concrete new family: blank b oncycle84,direction s=+/-1; input d1..83moves
to b+s*d, emits/swaps tile, then s*=(-1)^floor(d/2). duniquely identifies input,
so direct decryption recoversd=s*(tile_position-b)mod84 before updating direction.
This is reversible and perfectly isomorphic under affine position frame
x->A*x+B,A=+/-1. Commands1and3generate all168blank/direction head states, so
this is not just a regular84state translation model. Nevertheless blank parity
changes by dmod2, irrespective direction, so it falls under the new colour rule.
Parity-flip rule(-1)^d would instead have a redundant bit/84state invariant;
do not mislabel that older regular case as new.

Calibration: exhaust4cell boards/signs/statepairs/all length2input words to
check inverse and isomorphic ciphertext covariance, verify168reachable84cell
head states. Six genuine full-shape sources,2per payload offset, common arbitrary
tile board,37distinct dvalues including1/3and any forced prefix values. Generate
same4shared input groups; greedily enforce no immediate reversal (hence no
adjacent CTdouble) without retries. Physical prefixdecode preserves actual first
9values and66/5opening for included payload positions; ignored positions are
explicit externalprefix metadata at offsets1/2. Validate inverse, all word ties,
balanced generating colour solution, every matrixrow. This is exposed profile
conditioning, not statistical significance. No source fitted key recovery.

Independent auditor uses inverse tile-position tracking, literal XOR reduction
and nullspaces, all raw matrices/certificates/prior N632binding, source headstate
and physical replay and ciphertext isomorph/inverse checks. Budget30sec stdlib,
no native solver/worker/retry. Record exact inputs/key/source/code hashes and
ledger. Positionsraw0based/header-inclusive/half-open; offsets separately named,
actualfull1036retained, no substitutecorpus. Exclusion, if proved, is conditional
on commonboard+balancedcolourcocycle+selected equal-input hypotheses; other
state-dependent moves, changed layouts/resets/output rules or false word ties
remain open. No language/key/plaintext identification or general XGAK exclusion.
