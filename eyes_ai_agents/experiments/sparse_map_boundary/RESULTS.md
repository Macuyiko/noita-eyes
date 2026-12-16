# One isolated top-swap difference does not repair the three boundaries

All three previously selected passages reject the frozen one-change model
within the four fitting cells. No correction survived to generate a target
forecast. This is a conditional structural result, not a decipherment.

| Seed correspondence | Four fitting cells | Necessary moved-label support | Allowed |
|---|---|---:|---:|
| E2[39:71] to E2[74:106] | E2[71:75] to E2[106:110] | at least 4 | at most 3 |
| E4[57:90] to E5[58:91] | E4[90:94] to E5[91:95] | at least 5 | at most 3 |
| E4[68:102] to W4[71:105] | E4[102:106] to W4[105:109] | at least 4 | at most 3 |

## Model and derivation

Two uniquely labeled decks use the same fixed base F, followed by a top swap
selected by the current input, and emit the resulting top. Initial states,
base and selectors are arbitrary. Corresponding selectors match after the
seed's entry cell through its end, differ at most at the first following cell,
then match throughout the continuation. These are hypotheses about operations;
the ciphertext isomorphs alone do not establish them or plaintext equality.

Write R for the bijection between the two decks' card labels at equal positions.
A shared position permutation leaves R unchanged. Immediately before the two
different swaps, let the top labels be a,b=R(a), and selected labels x,y.
After the swaps,

    R_new R_old^-1 = (b y) (b R_old(x)).

This product is identity, a transposition or a 3-cycle, including identity swaps.
It moves at most three labels. Subsequent identical updates preserve R_new.
The test exhaustively permits every such correction, every compatible completion
of the seed's partial map, and every unspecified base and initial state. It is
a necessary relaxation: a surviving correction would not reconstruct a shared
cipher key.

Each seed's first four following pairs reject all 187166 candidate corrections.
Simple certificates explain the rejection without trusting enumeration:

* E2: the known source 77 requires correction 8 to 20. The new source 4 must
  output 54, which was already an image of a different seed source. Thus 54
  must move and its correction-preimage must lie outside the old image set.
  Labels 8,20,54 all belong to that old set, so a fourth moved label is required.
* E4/E5: prescribed edges 54 to 73 and 75 to 70 force four moved labels;
  the new source 62 outputting old image 8 forces a fifth.
* E4/W4: edges 73 to 14 and 54 to 82 force four distinct moved labels.

This excludes exactly one isolated chosen-operation difference at the first
boundary cell followed by common choices, under the specified base/top-swap
semantics and seed interpretation. It does not count actual plaintext edits,
exclude multiple changes, changing bases, independent read heads or general
deck ciphers, or establish where any change occurs. No alphabet cap or language
assumption enters. We did not expand the correction, boundary or fitting length
after seeing the result.

## Validation and exposure

Before target queries, exhaustive degrees 3..6 compare the candidate class with
all permutations. Twelve fresh physical 83-card paired-deck fixtures retain
their actual single 3-cycle corrections. Only 15 of 192 reserve cells receive
unique predictions; all 15 are correct, the other 177 UNKNOWN. Most candidate
sets remain large. This is a mechanics/compatibility validation, not successful
unknown-key recovery. A two-disjoint-3-cycle negative rejects.

Sixteen global relabelings of all 1036 target cells transport the same candidate
sets and results. They preserve copies and all equality dependencies and serve
as invariance checks, not null samples or independent replications. The stored
38 target evaluation cells have status NO_MODEL because fitting already failed;
they are not 38 incorrect forecasts.

All data and selected windows were previously inspected, including N228/N235
fringe failures. This is retrospective. Overlapping passages and same-panel
traces are not independent replications. Sole target corpus data/corpus.json
is loaded completely; queries use the specified ranges without replacing it.
Coordinates are raw, zero-based, header-inclusive, half-open.

Independent check.py regenerates all seeds and physical keys, replays 1248
fixture cells through inverse position maps, enumerates candidates using inverse
image constraints, verifies all stored candidates/unique predictions, proves
the three compact support certificates, checks all relabels and hashes. PASS,
with no producer/outcome corrections, timeouts or budget changes. The checker
also validates the lossless gzip packaging of the large candidate arrays.

Result JSON SHA-256 (uncompressed exact bytes):
2740203b735e087cdb03baf7f119e4b059dd106caa46337379b4d8de4de07ae1

Stored result.json.gz SHA-256:
cd806b235f09b29df7f9df7dbf50a44cb3695ac972c2edab48a2508273fd4d9a

Checker SHA-256:
1c4c56a791a9cf1a069595a54b27487c3c031989a8711f8cc2c39811282f73a2

All exact corpus, code, plan, fixture-input and key hashes are in the result.
Run `uv run --no-project python -X utf8 -B experiments/sparse_map_boundary/check.py`.
The general puzzle remains unsolved. This result does not justify an automatic
larger-edit or larger-support search.
