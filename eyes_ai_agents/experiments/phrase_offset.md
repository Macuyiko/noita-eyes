# N2218. How many different offsets does the exceptional move need?

All panels already exposed. Positions zero-based, half-open, header 0. No prediction split. Use phrase_fold.words() as an input hypothesis. Template positions are tokens, allowed to represent identical inputs. Every occurrence of a token reads one fixed slot and then moves the deck according to its assigned class. No initial order or alphabet of letters is prescribed.

## Three panels

Fit W1, E2 and E1 from raw 1 to end. Assume the first 24 tokens use A and at most four of the remaining 63 template tokens use B. Use N2215's necessary filters. Assume A is an arbitrary 83-cycle. This includes every nonzero cut because 83 is prime. Name slots along that cycle so A adds one. The extra offset of B at x is B(x) minus x minus one modulo 83.

* With a structural guard against doubles, 202 masks enter. None of the 18,559,962 mask and offset combinations survives when B has at most three distinct extra offsets. Enumerating all size-three sets includes smaller sets by padding.
* Without the guard, 14,870 masks enter. None of the 49,383,270 combinations survives with offsets contained in {0,a,b}. This covers an ordinary nonzero cut with an additional exchange of adjacent packets on exceptional steps. In physical slot order an exchange moves each affected card by one of two signed packet lengths. Changing the unit to normalize the cut just multiplies both lengths by the inverse step. Exchanging before or after a cut shifts the location of the packet boundary.

Neither statement limits the cardinality of the readable head set beyond the model. The first is a minimum of four different extra offsets on a fit under these assumptions. It does not say four suffice.

## Offset test

Let t be elapsed steps since the common start. For every card track its current slot minus t. This quantity stays constant between exceptional moves. Reuse a variable across panels for the same card after identical histories of exceptional times. Each read relates that variable to the token slot by adding t. Collapse those equations with offsets modulo 83. At each exceptional event, any one of the proposed offsets can be added independently. This relaxes determinism, order, and injectivity. Restrict a component origin to zero by translation symmetry and propagate possible differences forward and backward as 83-bit sets. An empty set proves inconsistency. Repeat with other high-degree origins if needed. No completeness assumption for survivors.

In phrase_offset.py the 202 masks each have one generated packet example and one with an extra rotation. All 404 planted triples survive. These controls check retention of known offsets, not recovery of a secret order. Source, input and previous mask hashes accompany results. The unguarded list is ordered as full_raw1_prefix_ordinary in phrase_sparse.json.

## Two-panel sensitivity check

Drop E1 entirely. Give W1 and E2 an arbitrary common deck immediately before raw 25. Use [25,end) on both, the remaining 56 tokens of words(None), and no guard. This check uses at most three B tokens. All 29,317 masks are enumerated directly without N2215 preselection. Test the 3,321 possible padded sets {0,a,b}, with 64 generated controls.

For surviving sets in phrase_paircut.json, phrase_exactcut tests the physical packet rule. For each cut step s from 1 through 82, let u,v be the sorted nonzero residues of sa,sb. For a proper adjacent exchange the two packet lengths must be 83-v and u since the lengths sum to less than 83. Set the first boundary to physical slot zero by translating the arbitrary starting deck. Swapping the two packets then cutting by s covers either operation order. Whole-deck exchanges are pure rotations and use a single normalized residue, tested separately at unit step. A no-op is included by the all-ordinary mask.

At an event use the actual location of the card to determine its destination. On a connected component of the collapsed equations every edge is now bijective. Try all 83 origins and reject only on conflicting assignments. Checking one component suffices for an exclusion if it already conflicts. Generated controls check the exact triple of step and packet lengths in 128 examples.

Of 29,317 schedules, 766 have inconsistent elapsed-time equations before testing offsets. Across the rest, 1,369,619 padded sets survive in 14,380 schedules (93 with two marked tokens and 14,287 with three). The physical check rejects all 112,932,127 remaining parameter cases including the pure rotations. Thus a nonzero cut with an additional adjacent packet exchange on exceptional steps fails even on these two suffixes with at most three marked template tokens. This does not cover four on the two suffixes alone, a different ordinary move, or other text structures.

phrase_cut_audit independently simulates all 83 positions per step and propagates slot assignments on the original card and token graph. It rejects 256 sampled target cases and accepts corresponding generated examples. This is a sample cross-check, not an independent exhaustive replication.

Compile phrase_offset.cpp and phrase_exactcut.cpp using g++ -O3 -march=native -fopenmp -static into tmp with matching exe names. Run python -B experiments/NAME.py in order for phrase_offset, phrase_paircut, phrase_exactcut and phrase_cut_audit. Each JSON records SHA256 digests and raw coordinates. The two-panel scripts read both full suffixes with no numerical interpretation of the output labels.
