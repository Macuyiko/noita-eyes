# One additional ordinary-deck head-coupling necessity

Model: fixed position permutations P_a per plaintext character, update D<-D P_a
then emit top, arbitrary initial decks per panel. ADD explicit distinct heads
h_a=P_a(0), as required for immediate character-by-character decoding in this
model. Distinct heads are NOT established for Noita and not implicit in N318's
weaker repeated-word screen. No language or input alphabet cap imposed.

For two successive inputs a,b after state D, entry and final output are D(0)
and D(P_a(P_b(0))). They agree iff h_b=P_a^-1(0). Since h_b are distinct, each
a has at most one returning successor b. Several a may share the same b;
reciprocity/injectivity of this successor relation is NOT required. False
return flags for the same pair must also agree, already a word-trace necessity.

Freeze six FIRST source assignments from N318 (3profiles x actual/control),
no re-selection or new source/key/search. For each panel, source input index i
(i>=1) and i+1 corresponds to raw[h1] ciphertext entry/body indices i-1 and i+1;
in full raw coordinates the three-cell trace is [i:i+3], inputs emit at i+1,i+2.
Compute all returning positive pairs and negative pairs, record a coordinate
certificate if one predecessor has two different returning successors. A failure
rejects ONLY the frozen assignment under distinct-head ordinary semantics, not
the source family or N318's weaker relaxation. Pass leaves UNKNOWN, no key.

Preflight: N318 known ordinary key with nine independent IVs must satisfy the
rule and directly match observed pair-return flags. Exhaust all n=3permutation
triples with distinct heads, all initial decks and all9input pairs. Full83point
random-known-key checks supplement mechanics. Explicit source xabxac with CT
0,1,0,2,3,2 has a->b and a->c returns, but must pass the old within-word necessity
and fail the new one. A concrete4point distinct-head key with several letters
returning to the same successor must pass (do not require a permutation or
symmetric relation). These are mechanics tests, not unknown-key recovery.

Budget exactly6frozen assignment scans +16global83-label renamings of each, all
full1036source cells loaded unchanged; h1modeled1027 only, no cross-panel joins.
Relabelings preserve all word/repetition/count structure and the result by
equality; invariance, not statistical null. All data/assignments pre-exposed,
no holdout or model fitting. Hash corpus/prior-source-fixture-keys/code/plan.
Independent checker inverse-position replay verifies every raw/source coordinate
and the distinct-head algebra, tiny cases and explicit positive/negative tests.
No automatic larger CSP search unless this short pass supplies a concrete reason.
