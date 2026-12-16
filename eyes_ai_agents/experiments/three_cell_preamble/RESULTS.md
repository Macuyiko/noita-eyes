# A three-symbol preamble does not rescue this book-source model

The first raw symbol varies by panel, while raw[1:3] is always [66,5]. A
three-symbol metadata/preamble is therefore a reasonable **alternate hypothesis**,
not an established header. This pass tests it once; it does not scan arbitrary
header lengths or change earlier N264's explicitly one-header-cell result.

The candidate plaintext pool remains the exact same 63 English book/tablet
fields and three normalizers from pinned N16/N264. Arbitrary excerpts within
fields are allowed; full body lengths must fit; no cross-field joins. The body
encoder hypothesis is a common-reset deterministic causal, locally injective,
one-character/one-output encoder, with no input alphabet size cap. Metadata must
not alter the body reset. Different panel IVs lie outside this test.

| Framing | Required P three-way fork | Required Q3 three-way fork | Source candidates, all three profiles |
|---|---:|---:|---|
| first cell metadata (replication) | 24 | 20 | 0 for both forks |
| first three cells metadata | 22 | 18 | 0 for both forks |

The depths are recomputed from all pairwise comparisons within E1/W1/E2 and
E4/W4/E5, not assumed. Determinism/injectivity requires the same source prefix
forks. Neither necessary local fork exists under any profile, so there cannot
be a full nine-passage assignment under these exact conjunctions. No full-tree
join, source selection or cipher fitting was needed. If a local fork had passed,
the nine-leaf join would have remained UNKNOWN; it would not be a source witness.

This result does **not** tell us whether [66,5] is a preamble, rule out other
sources, remove the role of different resets, or identify the cipher's framing.
It establishes only that this particular framing change cannot rescue these
candidate English book passages under the stated encoder model. Do not grow
the header-offset search or vary normalizers after this negative result.

All1036solecorpus symbols were loaded; h1 bodies1027, h3 bodies1009 plus27
metadata cells. Raw coordinates are zero-based, header-inclusive, half-open;
source positions index normalized fields separately. Target, common pair,
source and previous negative results had prior exposure: no blind prediction
or source discovery is claimed. No key, language, alphabet or plaintext is
established. No significance claim or statistical null is used.

Before source evaluation, both depth18/22 synthetic three-way forks recover;
losing one branch and duplicate-only copies reject under the same gate. An
independent checker regenerates all source profiles, all full-length candidate
domains, and checks all Hall subsets instead of enumerating branch assignments.
It verifies actual depths/lengths, both framing totals, all candidate inventories
and synthetic-input hashes. Current dependencies, result and checker are bound
in audit.json. Key hash is inapplicable: no cipher key is fitted.

```text
uv.exe run --no-project python -X utf8 -B experiments/three_cell_preamble/check.py
```

The small current N264 module is reused only for its normalizer and LCP helper;
it is hash-bound and imports no old workspace or large solver framework.
The source/corpus hashes are the unchanged N264 inputs. The puzzle is unsolved.
