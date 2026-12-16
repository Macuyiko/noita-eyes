# Fixed marker BWT row order versus the complete literal body-prefix tree

Question: does the marker-selected BWT first-column order respect every
nontrivial literal common-prefix clade of the nine bodies, and how selective
is this compatibility among the previously enumerated168 successor trails?
This tests a concrete header/body structural link, not equal plaintext or a
decoder. It was motivated by an external claim of trie-compatible ordering.

Sole full1036 data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Explicit bodies full[1:n], total1027. Build prefix membership groups for every
nonempty prefix; retain distinct groups with2..8members, and report their
complete depth ranges. A row order is compatible iff each such group occupies
one contiguous interval. Prefixes/equalities are ciphertext only.

Use N248's already fixed observed trail and all168 enumerated alternatives,
without selecting for BWT text or validity. For each, stable-sort its messages
by their observed header third digits, exactly the BWT first-column rule.
Report all group failures, number compatible, number distinct row orders and
compatible orders, and counts conditional on first itemE5. Also enumerate all9!
arbitrary row orders to give a finite combinatorial reference. These are
descriptive counts, not a p-value: corpus, marker model and external claim
already exposed; no untouched split, fitting or model extension.

Budget168sorts and9!row orders once. No alternate prefixes, approximate groups,
body transformations or metadata recipes after outcome. Calibration before
target: four supplied strings forming two disjoint pairs; exactly8of24orders
compatible, with explicit valid and invalid orders. Independent checker builds
clades from pairwise LCP thresholds (not prefix dictionaries), checks contiguous
membership by run counts, enumerates all168 cases, and obtains arbitrary-order
compatible count from the product of sibling factorials in the prefix trie.
These exact mechanics controls preserve the relevant prefix structure; no
random statistical null, language recovery or hidden key is asserted.

All positions zero-based, header-inclusive and half-open. Body-prefix depthd
names raw positions[1:1+d]. All target data previously inspected, including
body first-ten-symbol previews before this protocol. N248 inputs are hashbound;
do not execute its code or import any old framework.
