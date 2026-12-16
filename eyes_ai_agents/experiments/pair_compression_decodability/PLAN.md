# Fourteen-card general pair-pivot compression and unique decoding

Construction theorem, not an actual plaintext/key fit. Fixed14card deck, pivot0,
input alphabet is a fixed set H of distinct unordered pairs of nonpivot positions.
Each input emits a fixed label of the two card identities there, then applies
one of the two fixed3cycle orientations through0. Common initial deck, no extra
emissions/state. Label chart may alias pairs. Unique decoding means arbitrary
finite input messages determine distinct ciphertext messages given the key.

Prove: if all14 positions are active, generated position group isA14. If H has
both incident and disjoint pairs of edges, any noninjective pair chart creates
a reachable same-state input collision. For13nonpivot positions, |H|>=13 forces
both motifs. More strongly, full coverage forces an incident pair; if H has no
disjoint pair it is the full12-edge star. Thus the only potentially reversible
noninjective full-active case is exactly that12-symbol star, and its chart
fibres must be matchings. Forward-star version was tested inN839.

Do not confuse observed83 symbols with an established complete output alphabet.
Common-reset14cardmodel with83distinct observed labels needs all14active, but
an injective91-output chart with8unobserved labels remains open. The theorem
requires noninjective chart (e.g. actual full codomain83), not merely83observed.

Finite verification budget: enumerate every full-support selector graph on
2..5nonpivot vertices and exact generated groups, compare with alternating-group
size. Enumerate all selector graphs on2..6vertices to check matching/intersection
classification. General14proof is elementary support induction, not extrapolated
from those tests. Construct13/37symbol keys (full12star plus extra edges), two
83-label charts (proper disjoint aliases and an incident-alias variant). For8192
fixed-seed64input star histories fromidentity, preserve first reachable ambiguity
witness for each of4key/chartcases; verify two distinct complete messages have
identical ciphertext. No probability or puzzle-fitting claim.

Also enumerate4095 non-all-forward star orientation masks, using a constructed
even entry deck for each, to verify a two-input ciphertext double. Reachability
follows from theA14 theorem; don't claim an explicitly recovered history for
every mask. All-forward orientation has matching-fibre no-doubles but loses
universal perfect isomorphism (general proof + N839reachable examples). These
universal properties are hypotheses, not established requirements on the Eyes.

Controls:12-symbol proper-alias star remains uniquely decodable, demonstrated
by its matching fibres and every sampled reachable state's distinct12outputs.
Independent inverse-position replay verifies all ambiguity certificates and
orientation doubles; independent group closure/checks verify the finite algebra.
Load/hash sole actual1036corpus only for observed-alphabet premise, no substitution.
No solver/timeouts/held-outforecast/language/claimofhistoricalcipherexclusion.
