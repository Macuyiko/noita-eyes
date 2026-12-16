# Exact nine-passage source prefix tree, independent of the cipher key

Hypothesis: first raw cell is external metadata; each body uses a common
reset deterministic causal encoder with one output per input character and
an injective plaintext-to-output map at every reachable state. Then first
plaintext disagreement and first ciphertext disagreement coincide. Identical
initial prefixes induce identical states by determinism. Thus the exact LCP
tree is invariant. This does not cover panel-dependent initial states,
randomized/homophonic encoders, noninjective readouts, variable-length units,
transposition, different header policies, or arbitrary cipher families.

Source hypothesis: each of9plaintexts is an arbitrary contiguous passage in
the already retained Gutenberg45046 Finnish Grimm collection. Overlapping
passages permitted. Do not infer this source from Fi or CRC; it is one explicit
candidate with a prior narrow N146 test, now evaluated under a different
mechanism-independent necessary condition. No new edition/download/normalizer.
Reuse EXACT N146 NFC/lowercase a-zäöå letters-only and excluded-runs-to-space
normalizations, preserving all text between Gutenberg START/END markers.

All1036 sole data/corpus.json cells loaded, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
body full[1:n] lengths98,102,117,101,136,123,118,119,113 total1027.
Raw zero-based/header-inclusive/half-open. Normalized source starts zero-based;
each passage [start:start+bodylength]. All target/source exposed; no blind split.

Exact observed tree to match, derived from the complete body pairwise LCPs:
root shared2; P={E1,W1,E2} shared24 then3different nextcharacters;
Q={W2,E3,W3,E4,W4,E5} shared5 then distinct W2,W3,Q4children;
Q4={E3,E4,W4,E5} shared9 then distinct E3,Q3children;
Q3={E4,W4,E5} shared20 then3different nextcharacters. Root P/Q thirdcharacters
must differ. Require every selected complete passage to fit its panel length.
Passing proves only source-prefix compatibility, not full plaintext/cipher fit.

Budget both frozen sources/all source starts with at least98characters left;
group source suffixes by their first25characters, enumerate all24prefixes and
20prefixes admitting their required three distinct nextcharacters and length
assignment. For each Q3candidate, exhaust all occurrences of its9prefix for
E3 and5prefix for W2/W3, requiring the fixed distinct nextcharacters. Combine
P/Q only if same2prefix and different thirdcharacter. Stop at first full
witness if present; otherwise all finite candidates must be exhausted. No
partial-tree near-miss promoted, no source extensions or depth retuning.

Before target source matching, synthesize9letter passages with this exact
shape and lengths, concatenate them with separators, and recover a compatible
complete fingerprint. An injective positional-shift83encoder must preserve
their pairwise LCPs. A damaged source separating P's2prefix from Q's2prefix
must fail while retaining the internal P/Q structures; a uniform source must
fail. Same complete search for controls. These are exact mechanics controls,
not statistical nulls, unknown-key recovery or evidence for this source.

Independent checker: regenerate normalized texts from raw bytes; derive the
target pairwise LCPs; build ngram dictionaries instead of sorted suffix groups;
use Hall subsets for leaf-length/extension matching rather than producer DFS;
independently verify all candidate stages/full witnesses, calibrations and
input/code/source/plan hashes. Exact exhaustion permits only this source and
model-conditional exclusion. UNKNOWN/resource failure never an exclusion.
