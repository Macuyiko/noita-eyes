# One sparse relative-map correction at a repeated-passage boundary

Frozen before target computation. Previous turn N341 completed and recorded;
it supplied negative readout evidence, not a solution. N228 tested unchanged
maps across gaps, N235 unchanged composite fringes, N335 arbitrary free-map cut
counts. None tested this one sparse correction with frozen future predictions.

Hypothesis: two decks update D <- D compose F compose swap(0,j), then emit top.
F is shared and fixed, both decks have unique labels. The chosen selectors
match through each seed after its entry cell, may differ at exactly the first
cell after the seed, then match for the rest of the aligned continuation.
Initial states, F, selectors and plaintext are unspecified. Seed equality of
chosen operations is a hypothesis, not a ciphertext observation.

The relative label map R is unchanged by common F and common swaps. One pair
of differing star swaps changes it to tau compose R, where tau is identity,
a transposition (one selector zero), or a 3-cycle (two distinct nonzero
selectors). Hence enumerate EXACTLY 187166 tau choices on 83 labels. This is
a necessary relaxation, not a common-key reconstruction or sufficiency proof.

Use only three previously selected seeds: E2[39:71]~E2[74:106],
E4[57:90]~E5[58:91], E4[68:102]~W4[71:105]. For each, fit tau and extend its
partial relative map using exactly four following paired cells. Freeze ALL
compatible corrections, never choose one by evaluation. Evaluate the entire
remaining aligned suffix (within each panel). A prediction is made only if
every retained correction and every bijective completion agree. Empty fitted
set or a wrong unique forecast falsifies ONLY this necessary one-change model
for that seed. A compatible case is not proof of the mechanism or plaintext.

Full data/corpus.json, 1036 cells, sole target corpus. Raw zero-based,
header-inclusive, half-open coordinates; no header role assumed. Everything
is preexposed, including earlier failed fringes: retrospective, not blind.
No gaps, reordering, extra changes, source search, letters, language fitting
or parameter sweep. At most three exhaustive 187166-candidate target fits.

Before targets: exhaustive tiny degrees 3..6 compare candidate enumeration to
all permutations with allowed cycle types; twelve fresh 83-card physical
paired-deck fixtures (seeds 342000..342011, 32 seed cells + 4 fit + 16 reserve)
have one differing nonzero selector then common choices; original relative
correction must survive, any unique forecasts must be correct. No filtering
or resampling. A six-label two-disjoint-3-cycle negative must reject.
Sixteen global renames of the full target corpus receive identical query and
budget and must transport candidate sets/predictions. These preserve all
observed equality patterns; they are invariance checks, not statistical nulls.
No target-specific significance claim is sought. Stop after these queries;
no additional corrections, fit lengths or boundaries after failure.

Independent checker: explicit permutation composition and inverse-position
physical replay, source coordinates, candidate sets and bijective extension,
prediction outcomes and hashes. No optimizer or foreign code execution.
