# Nine-passage prefix fingerprint: letters-only rejected, spaces compatible

This is a source test without a chosen deck, numeric update or key. Under
the stated common-reset deterministic, one-character/one-output, locally
injective encoder hypothesis, plaintext and ciphertext have exactly the same
longest-common-prefix tree. Proof: equal input prefixes produce equal states
and outputs; at the first unequal input, injectivity forces unequal outputs.
All conditions matter. Randomized/homophonic, variable-length, transposition
or different-initial-state models are outside the deduction.

The candidate source is the previously retained Finnish Grimm collection,
Gutenberg45046, not an established plaintext source. This differs from N146's
endpoint-rank test. Its two exact prior normalizations were reused unchanged;
no new edition, word repairs, tale selection or accent changes were introduced.

| Normalization | Source characters | Eligible starts | P24 forks | Q20 forks | Complete Q subtrees | Full tree witness |
|---|---:|---:|---:|---:|---:|---|
| Finnish letters only | 399367 | 399270 | 15 | 42 | 4 | None |
| Same letters plus collapsed spaces | 465383 | 465286 | 31 | 110 | 25 | Yes |

Each fork includes a complete passage-length assignment, not only repeated
substrings. A full witness needs the entire nine-leaf structure, exact branch
depths2/5/9/20/24 and every panel's complete body length. Arbitrary source
offsets and overlapping passages were allowed. All qualifying fork stages
were enumerated before combining; the positive case stops at its first full
witness as declared. Negative letters-only case exhausts all candidates.

Thus the letters-only source hypothesis is excluded under this exact encoder
model and external-header policy. The spaces version is only compatible with
the prefix relaxation. No cipher key or complete encoder has been fitted.

The compatible passages illustrate why a readable witness is insufficient:
the P group begins with the normalized fragment ` kaupungin musikantiksi `,
while the Q3 group begins ` kolmantena päivänä `. Other selected passages
include entries in the book's contents list. This construction matches every
pairwise LCP and complete length, yet has no independent claim to be the Eyes'
meaning. Do not use these fitted passages as recovered cribs, infer Finnish
from this compatibility, or claim the book generally excluded.

## Exact witness coordinates

Normalized fi_space offsets, zero-based [start:start+length]:

| Panel | Start | Length |
|---|---:|---:|
| E1 | 185283 | 98 |
| W1 | 184037 | 102 |
| E2 | 184535 | 117 |
| W2 | 427 | 101 |
| E3 | 117452 | 136 |
| W3 | 1194 | 123 |
| E4 | 159734 | 118 |
| W4 | 285669 | 119 |
| E5 | 380523 | 113 |

All1036 sole corpus cells loaded. Bodies explicitly raw[1:n],1027 symbols;
first cells external metadata/common body reset is a hypothesis. Raw
coordinates zero-based/header-inclusive/half-open. Source starts index the
specified normalized full Gutenberg body, including front matter as in N146.
All target/source previously exposed; no blind prediction or likelihood claim.

## Checks

Before target source search, a synthetic nine-passage tree with the same
shape/lengths is recovered; an explicitly supplied positional-shift83 encoder
preserves its LCPs. A damaged source retains the separate internal P/Q forks
but breaks their common root and is rejected; a uniform source also rejected.
These are mechanics controls, not statistical nulls or unknown-key recovery.

Independent checker regenerates both normalized sources from pinned raw bytes,
builds source20/24gram dictionaries instead of sorting suffixes, uses all Hall
subsets for branch/leaf-length feasibility instead of producer DFS, regenerates
every candidate stage and full-tree existence, validates all36 pairwise LCPs
of the positive witness, all calibrations and current code/input/plan hashes.
Fresh auditPASS. No changed model, branch depth or source after outcome.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/source_prefix_tree/run.py
uv.exe run --no-project python -X utf8 -B experiments/source_prefix_tree/check.py
```

Corpus SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw source SHA256b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2.
Result SHA25695ccc32da9f1c780c5281f402d4ce42fa357e27c1050c7e75f1b71fb3ac951d7.
Other normalized-text, code, protocol and checker hashes in audit.json.
No recovered language, key, mechanism or plaintext; puzzle remains unsolved.
