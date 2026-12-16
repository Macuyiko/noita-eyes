# N20 — audit a historical purported prediction before using it for recovery

## Model and question

The old read-only petri/ISOMORPH_LATTICE_RESULT_20261017.md calls composition
of observed isomorphs a new prediction that chance relations would not satisfy,
and describes W1 as 30-periodic. Its implementation uses full, header-inclusive
coordinates and equality-pattern matches, not authenticated plaintext.
These claims are retrieval leads only (ledger H02), not baseline facts.

For sequences A,B,C, equality-pattern isomorphisms A<->B and B<->C restricted
to the same middle interval necessarily imply A<->C: composing two bijections
is a bijection. Thus testing that restricted composite has no power to
distinguish repeated plaintext from coincidental pattern matches. This does
not invalidate the original local isomorph observations.

Load ONLY data/corpus.json as the analysis corpus, all 1036 symbols unchanged.
No plaintext equality, cipher key, language or recovered character is assumed.
All coordinates zero-based, header-inclusive, half-open.

## Frozen finite checks, falsifiers and evaluation

No cipher/key/language search. Fixed exact checks:

1. Reconstruct W1[33:66] <-> W1[63:96], length33, reported by the old record.
   Check maximal right extension with the same starts; retain the first
   contradictory pair as a source-grounded equality/inequality certificate.
2. Its self-composition on middle overlap W1[63:66] gives ONLY
   W1[33:36] <-> W1[93:96], length3. List the source-coordinate generator
   pairs proving that all outer equality comparisons are logically entailed.
   No portion of this is an independent test of the generator hypothesis.
3. Test the explicit stronger global-clock hypothesis: one bijection sigma
   satisfies W1[i+30]=sigma(W1[i]) for ALL i in [1:73]. Fit the partial
   bijection on first30 pairs i in[1:31], freeze it, then check the remaining
   pairs i in[31:73]. A conflicting repeated input or output is an exact
   exclusion of THIS global hypothesis. Unknown entries remain UNKNOWN; do
   not fill them. Also check separately whether the three complete body
   blocks [1:31], [31:61], [61:91] have the same equality pattern.
4. Do not shift the origin/window/period after evaluation. The local match
   may still be real even if a global clock interpretation fails. No broad
   periodic/progressive-cipher, language or repeated-plaintext exclusion.

The data and the source claim were previously exposed. The frozen partial-map
check is retrospective; the composition is a theorem, not a blind forecast.

## Capability, controls and budget

Exhaustively generate all 3^4 middle words over3labels, and all6 left and6
right permutations:2916triples. Verify that BOTH premises and the composite
are isomorphic for every case. Include an explicit broken-composite negative
whose first two words are isomorphic but third is not; the second premise must
fail too. This demonstrates why a composite cannot fail while both premises
hold. No fitting or selection budget: all fixed cases are checked once.

For the periodic partial-map verifier, recover16synthetic full83-label
permutations from complete training pairs and predict the held-out second
application exactly. Inject one incompatible held-out value per case and
require a source-pair contradiction. Tiny exhaustive permutations on3labels
cross-check partial-map compatibility versus all6possible completions.

16 global random renamings of the full corpus must preserve all pattern/
compatibility results. These are invariance controls, NOT discovery nulls.
Do not assign significance to the necessarily invariant composite or destroy
the original relation to manufacture a contrast. Same zero fitting budget.

Independent checker imports no runner and uses all pairwise equality
comparisons rather than first-occurrence pattern coding, exhaustively verifies
tiny completion results, and reconstructs all real conflict certificates
directly from data/corpus.json. Record hashes of input/protocol/runner/checker;
key=null. Record the reviewed historical source/code hashes as provenance,
but never import/execute old code or use an old analysis corpus. Append a
concise ledger correction and run python -B verify.py. The full solve remains
the goal; this audit only prevents an invalid clue steering the next recovery.
