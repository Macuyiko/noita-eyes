# Joint chart compatibility across the early repeated passages

**Thirty-nine explicit affine rank charts realize all four early copies
with identical step-ratio code tapes and exactly one disagreement in the
E1/W1 stutter.** The disagreement is the forced one at raw 38, as predicted
by N1148. There is one witness for each of 39 distinct stutter multipliers.
This is joint physical compatibility for the early windows.

All 39 frozen 47-label cores fail each of the three late-triangle maps
and the W4/E5 pre-junction map. Those four checks use 10, 10, 9 and 9
correspondences respectively whose endpoints are already pinned by
the early core. Rearranging the other 36 ranks cannot make any of those
39 cores satisfy a late equal-code passage. The late ciphertext and its
alignments were previously examined and were kept outside this fit.
This is an extension failure for the returned cores, with other early
cores still possible.

## Complete observed-path tests

The four early copies are W1[34:57), W1[64:87), E2[39:62) and E2[74:97).
Their comparison adds six partial maps. The stutter contributes only
the prefix required to attain N1148's one-disagreement bound: raw [34:38)
for ratios or [34:39) for the projective rule. The late comparisons use
the three N1056 triangle maps and the separate pre-junction W4/E5 flank.

The exhaustive observed-path graph asks whether composition can fix one
determining frame and move another symbol. It finds no such word in any
of the four nested layers. With all maps present, the affine graph has
90,468 active ordered triples and the projective graph has 2,021,688
active ordered quadruples. The affine multiplier test also yields no
contradiction. With the pre-junction map included, the loop equations
have rank one modulo 2 and rank one modulo 41, and force none of the
4,970 recorded probe vectors to have multiplier one. Positive controls
survive the tests, and the deliberately corrupted controls give explicit
contradictions. The graph tests leave unobserved edges and additional
constraints from arithmetic outside their reach.

## Physical chart construction

An initial bounded sample gave no witness. The subsequent scan fixes the
ranks of labels 14 and 51 to zero and one, which makes the stutter map a
scaling. Its multiplier excludes 1 and −1 because the stutter prefix
contains the distinct chain 51 → 26 → 20. The remaining three affine
shifts are linear unknowns once the four multipliers are selected.
The primary component has 47 labels, and the other two have 7 and 4.
For a full-rank primary solution, the search checks that its label
ranks are distinct and searches the two remaining component translations
for disjoint placements. Unobserved labels fill unused ranks.

The scan covered 32,719,074 of the 44,109,440 multiplier tuples.
Each of the 80 stutter-multiplier slices stopped on its first witness or
exhausted its product. There were 780,337 inconsistent primary systems,
4,721 consistent rank-deficient systems left open, and 120 full-rank
primary systems with distinct ranks. These counts cover the attempted
prefixes of the slices. The 39 charts give constructive evidence of early
compatibility. They do not count or exhaust the compatible chart set.

The independent audit checked graph edge counts, replayed the control word
certificates, exhausted 11,435,740 shift vectors across 20 independent
linear-system checks, and replayed all 39 charts by literal modular division.
It did not independently enumerate the complete target path graph.
All 1,036 Eyes symbols were loaded. Coordinates are zero-based,
header-inclusive and half-open. Input, code and witness hashes are recorded
in the JSON receipts. No language or plaintext is inferred. The assumed
equal latent codes are stronger than equal plaintext when homophones exist.
