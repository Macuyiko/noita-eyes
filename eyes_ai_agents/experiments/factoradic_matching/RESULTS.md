# N101: complete 83-state encoders exist under the fixed model

Exact matching finds28 disjoint covering pairs among the57 nonuniversal
classes, versus N100's19 greedy pairs. A directly checked odd-component bound
certifies that28 is maximum for this graph. There are833 eligible edges after
reserving the three universal singletons (N100's1,007 included their edges).

All four predeclared sizes26/27/29/30 now have explicit total keys. Every
state/character combination and all27,224 valid channels across those four
keys were checked. Sixteen fixed-seed streams,16,000 abstract colors total,
roundtrip within ranks0..82 without adjacent equal states. These are arbitrary
colors with supplied keys, not recovered meaningful plaintext.

A further exact deduction is that31 is the maximum possible image size for any
total60-class key under this model, including groups larger than pairs. Only
three classes are singleton covers, so k colors need at least2k-3 classes;
60 classes imply k<=31. The three singleton covers plus the28 disjoint pairs
give31 disjoint covers; the unused class can join any group. The independent
checker constructs and verifies that consequence without another matching search.

The complete83state design is therefore compatible with ordinary26..30character
alphabets. This removes the greedy-construction obstacle; it supplies no evidence
that Noita uses this interpretation. N99's incoherent readings remain failures,
not solved or repaired by these new toy keys. No language fitting was performed.

The blossom solver agreed with independent subset recursion on all1,100 simple
graphs of orders0..5 plus100 fixed random graphs of orders6..12. The separate
checker imports no matching solver: it recomputes literal permutation actions,
checks disjoint edge witnesses and the counting upper certificate, all keys and
streams, and rejects four damaged artifacts. Both producer and checker are by
the same agent; independent implementation is not independent authorship.

Commands: `uv run --no-project python -X utf8 -B experiments/factoradic_matching/run.py`
and `.../check.py` (write-once outputs). Computation0.094 seconds.
Report SHA256 c51121b3f1d8c1d484eafe97a30dd7a5650f66bc8ca339b135ab9c088dd92c70.
Checker SHA256 6a1f3e56c9f585b9b35dbd48e6c5c2cdde7b7f8d79cce580f44b50f11d0700c0.
Output binds code, protocol, N100 report, N98 kernel, and full corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 (1036 unchanged).
Positions remain zero-based/header-inclusive/half-open; abstract class IDs and
colors are not glyph positions or established letters. No target plaintext,
language, historical mechanism, authorship, or solution is claimed.
