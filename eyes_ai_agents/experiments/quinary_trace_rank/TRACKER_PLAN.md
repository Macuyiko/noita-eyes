# Tracking the hidden coordinate from visible eyes

Keep the input-selected affine updates from N597. Impose
a shared affine tracker of the hidden coordinate using
its old value and the two successive visible triples.
This general tracker is equivalent to
h_next = a*h + w dot current_eye + c:
subtract the next-eye term from the definition of h.
The change of hidden coordinates is affine and invertible.
It preserves shared raw-1 initialization. Normalize the
common raw-1 hidden value to zero, absorbing the change
into c, and quotient nonzero (w,c) by hidden scaling.

Enumerate all five values of a and all 157 normalized
coefficient vectors, for each of the six direction charts.
Test both entry conventions, main windows, all full
Caboose gaps and the deduplicated repeat-only case.
Work from body transitions after raw position 1.
For each candidate, compare the augmented affine
dependence kernels at the two ends of every tied input.
For survivors, independently replay affine compatibility
and check unique input-class merging. An all-fail result
excludes only the fixed affine tracker and shared reset.

A four-coordinate reversible plant uses an affine tracker
and distinguishable plaintext increments. Compare the
same full enumeration on eight fixed global relabel
controls, which preserve ciphertext equality structure.
All target input policies and ciphertext previously exposed.
No language fit or heuristic cutoff.

Exact vector screening can leave many compatible coefficients.
Audit the first passing tracker in each chart and factor,
plus the plant's supplied key, rather than replaying the
full decoder merge for every passing coefficient. Keep all
screen survivor counts and keys. The first exhaustive
replay job was stopped after measured CPU time exceeded two
minutes; no thresholds or candidate sets change in the rerun.
