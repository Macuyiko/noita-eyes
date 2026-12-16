# Safe local canonicalization of the head-name gauge

Use N652's proven position/input renaming symmetry. For each hidden card
vertex, order its incident ciphertext labels and retain the first two.
These two-label signatures differ between vertices: two edge-incidence
sets share only their one common edge, so cannot share both minima.

For adjacent nonpivot positions i,i+1, if that head is not in the allowed
input palette, swapping the positions preserves all allowed generator
orientations. It swaps only their signatures. Choose a representative
with signature[i]<signature[i+1] whenever that adjacent head is unused.
Existence: take a lexicographically minimal signature vector in the finite
renaming orbit. An unused adjacent inversion would admit a decreasing swap,
contradiction. These local cuts need not choose a unique representative.

Encode via inverse chart, minimum incident eye, and second minimum after
excluding the first. Compare encoded ranks T*first+second. Reify each cut
by NOT used[adjacent_head]. Used flags may include unseen allowed inputs;
they remain existential with the global alphabet cap. A chart-only future
decoder must count observed inputs union inverted-signature adjacent heads
when checking existence of a compatible allowed palette.

Checks: all216 exposed source650000 gauge charts, exact count of cut
survivors, greedy normalization by decreasing adjacent swaps and physical
replay under a global input-code bijection. Independently check existence
for every allowed-head subset and every preference order at n3..6. Known-
assignment native kernel checks compare the implemented inverse/minimum
constraints against direct signatures, including rejected representatives.
These are tiny oracle checks (one worker allowed), not recovery searches.

Budget at most1000000 tiny combinatorial cases,256 known-assignment native
checks (source216 plus40 fresh small kernels),3seconds native/check and
60 total wall seconds. UNKNOWN stops native validation, never excludes a
class. No large unknown-chart solve or actual Eyes fitting here. No changed
metric repairs prior results; validate cuts before a separately registered
16-worker recovery trial with training-frozen global symbol alignment.

This source is exposed; no blind/predictive or language claim. Preserve all
1036 actual corpus cells; they only supplied source lengths. Raw zero-based,
header-inclusive, half-open. Save source/key/kernel/code hashes and exact
coordinate/used-palette assumptions. Cuts preserve plaintext modulo global
symbol renaming, not fixed numeric head labels.
