# No nine within-field English book passages under the common-reset model

The fixed 63 English book/tablet fields from N16 contain no nine-passage
assignment with the observed exact body prefix tree, under any of the three
unchanged normalizations. Unlike N16/N112, **arbitrary excerpt starts** are
allowed and no static substitution or endpoint-deck rule is assumed.

| Profile | Normalized source characters | Eligible starts | P24 forks | Q20 forks | Nine-passage witness |
|---|---:|---:|---:|---:|---|
| letters | 6266 | 2896 | 0 | 0 | none |
| letters and collapsed spaces | 7656 | 4057 | 0 | 0 | none |
| collapsed-space printable text | 7951 | 4295 | 0 | 0 | none |

Every eligible start supports at least the shortest complete body (98 symbols);
individual leaf assignments also require their own complete body lengths.
Passages can overlap and reuse fields, but cannot cross field boundaries.

## Why this tests a source before choosing a key

A deterministic causal encoder with a common initial state and injective output
at each reached state preserves exact longest common prefixes: equal prefixes
produce equal states/outputs, and the first different input must produce a
different output. This includes many changing-alphabet mechanisms, not only
static substitutions. It imposes **no input alphabet size cap**.

The observed E1/W1/E2 bodies agree for 24 symbols and then branch three ways.
Their hypothetical plaintexts must therefore do so under this model. No
eligible 24-character source prefix in any tested profile has even two distinct
next characters: the independently checked maximum is one. Hence the required
three-way fork is absent, regardless of key. The other six-panel subtree also
lacks its three-way depth-20 fork. Both inventories were fully enumerated.

The conclusion is conditional on a common body reset, one input character per
output, local injectivity, first cells being external metadata that do not alter
the body reset, and this exact source/version/profile pool. It does not exclude
other texts, translations, editions, combinations crossing fields, different
panel IVs, homophony, variable-length codes or transposition. The first-cell
interpretation and source identity are hypotheses, not observations.

## Inputs, exposure and checks

Source: the same pinned vexx32/noita-data 2023 extraction as N16, commit
`7b6eca945caa3f2fad7f759142cdd44033d80e5b`, Git blob
`538ab36fc2304fd1f9040406acff17c40f30b062`, SHA256
`85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a`.
Field selection and all three normalizers are unchanged. This is not a claim
about every Noita text or authenticated original Eyes-era game files.

All 1036 cells come from the sole `data/corpus.json`; the explicitly selected
bodies raw[1:n] total 1027. Raw coordinates remain zero-based, header-inclusive,
half-open. Passage offsets are separately named normalized-field coordinates.
The full target and source had prior exposure; there is no blind holdout or
forecast. No cipher key or character mapping was fitted.

Before source evaluation, a full-shaped synthetic nine-passage tree containing
letters, digits and punctuation yielded a valid complete witness. Changing
only the P group's root preserved its internal fork but removed the joint
witness. Uniform-source and duplicate-copy negatives also reject. These are
logic controls, not a frequency null or evidence of statistical significance.

An independent checker regenerates source profiles and uses all Hall subsets
for leaf-to-branch assignment feasibility instead of producer DFS; it audits
all candidate stages, both absent tree joins, all 36 witness LCPs and all four
calibrations. Current input/source/code/plan/result/checker hashes and the exact
synthetic-input hash are retained in `audit.json`; key hash is not applicable.

```text
uv.exe run --no-project python -X utf8 -B experiments/book_passage_prefix/check.py
```

Result SHA256 `f5d08f078fdd33e6b70ab8496ed885655c23b9f9027b42ce202d278bb15d8135`.
No recovered source, text, language, key or mechanism; the puzzle is unsolved.
