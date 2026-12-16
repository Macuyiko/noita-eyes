# Nine arbitrary in-game book passages, without a cipher key

Candidate source: precisely the same 63 English localization fields selected in
N16 (key contains book or tablet), from its pinned 2023 common.csv. Reuse its
three exact normalizers: letters, collapsed-space letters, and collapsed-space
printable text. Do not alter fields, edition, language, normalization or join
fields after evaluation. Unlike N16/N112, arbitrary starts and complete passages
ending anywhere WITHIN a field are allowed; no static substitution/MTF assumed.

Model: a common-reset deterministic causal encoder, one input character per
output, injective at each reached state. First raw cell is external metadata
and does not change the body reset. Under this hypothesis, input and output LCP
trees are identical. Source text and metadata/header interpretation remain
hypotheses. Different resets/IVs, homophony, variable-length coding and
transposition lie outside the deduction. No input alphabet cardinality cap.

Falsifier: exhaust all within-field starts supporting each full body length;
if none of their nine-passage assignments has the exact 36 pairwise body LCPs,
exclude only this source/profile/model conjunction. The known target tree has
depths 2/5/9/20/24. Arbitrary overlaps and field reuse are permitted. A prefix
witness is compatibility only, not a key, source identification or plaintext.

Budget: all three profiles, all starts, no fit timeout; enumerate all P24 forks,
all Q20 forks and complete Q subtrees; stop at first complete nine-leaf witness
within each profile or exhaust joins. No language scoring or cipher fitting.
All target/source previously exposed; there is no blind evaluation split.

Recovery/controls before target search: full-shaped nine-passage synthetic tree
with digits/punctuation as well as letters; same algorithm/budget must recover
a complete witness. Break only P's root (preserve its internal fork) and require
rejection; uniform-source and duplicate-copy negatives. These check mechanics,
not statistical significance. Independent checker uses Hall subsets for leaf
matching rather than DFS, audits all stage inventories, regenerates source
profiles and validates all 36 witness LCPs. Record source/corpus/code/protocol
and synthetic-input hashes. Full1036 sole corpus; body raw[1:n]1027; source
coordinates are separately named normalized-field zero-based half-open spans.
