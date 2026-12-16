# N39 — exact cap-30 endpoint-selector exclusion, no plaintext

**The 688 training cells force 47 distinct selector ranks under pure
move-to-front, whatever the initial decks.** Therefore the specified model
with at most 30 globally fixed selectors is excluded. Reversal/complement
gives the same result for move-to-back. A 31-rank source-grounded certificate
is independently verified and printed in `CERTIFICATE.md`.

This is a narrow, exact model exclusion, not a recovered cipher, language,
plaintext or initial key. In particular it does NOT exclude homophonic rank
maps, extra updates, state-dependent selector mappings or broader deck ciphers.
The full solving goal remains unachieved and active.

## Why this is new scope

M01 already proves the repeat-rank identity. N07/N08/N13/N14's homophonic
language-recovery failures remain unchanged and are not exclusions. Two relevant
historical read-only notes were consulted: the old recency and reserve-stride
screens depend on proposed equal-operation correspondences. N39 uses NO such
correspondence, crib or plaintext equality. It tests only the cardinality of
the required selector set, in a distinct deterministic-selector subfamily.
No archived code or old solver is an executable dependency.

The model outputs the card at a plaintext-selected position and moves that
card to an endpoint, with no other movement. The active selector set has at
most 30 values anywhere in 0..82; it need not be a contiguous window. Even
separate arbitrary initial decks per panel cannot repair the bound. A fixed
deterministic alphabet of at most 30 characters is one way to satisfy this cap;
neither that alphabet nor its language is established for Noita.

## Exact calculation and evaluation

For a repeated card at t with immediately preceding occurrence u, the front
rank is the number D of distinct labels in [u+1:t). After u that card is first;
each distinct intervening card enters ahead of it once, and further copies
only reorder cards already ahead. Thus rank D is initial-key independent. A
complete selector set must contain every such rank. Back ranks are 82-D, a
bijection preserving support cardinality.

Use all 1,036 canonical symbols in the sole analysis corpus `data/corpus.json`,
SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Positions are zero-based/header-inclusive/half-open. The preregistered training
split is the first floor(2*n/3) cells of each panel, including all first symbols.
The cap 30 is frozen before this computation. No key is fitted; key/hash are null.
No language, letter assignment, score optimization or plaintext alignment enters.

| Quantity | Training | Complete corpus diagnostic |
|---|---:|---:|
| Cells | 688 | 1,036 |
| Repeated-card cells with exact forced rank | 240 | 474 |
| Distinct forced ranks | 47 | 59 |

The training rank set is

```text
1..37, 39..47, 49
```

The full set is

```text
1..51, 53, 54, 55, 59, 60, 61, 63, 66
```

These are model-conditional required ranks, not ciphertext values promoted to
plaintext. The complete-data count 59 is an additional lower bound on the
needed selector diversity under this model, not a new fitted cap or evaluation
gate. Suffix ranks retain their actual prefix histories. All target data and
the recency theorem were already exposed; no blind target forecast is claimed.

The frozen cap decision is already forced by the 31 training events in the
certificate. No excluded key is rescued or chosen using the suffix. The result
does not claim a 47- or 59-selector compatibility witness: first-occurrence
constraints and shared key consistency have not been solved.

## Calibration and controls

All preregistered checks pass, with independent implementations compared before
target computation and again in the final audit:

- All 1,024 degree-4 length-5 streams × 24 initial orders: 24,576 key/stream
  cases, checking both endpoint directions, every repeated rank and the bound
  against complete selector support. Exact minimum support is enumerated per
  stream. There are 672 tiny stream/cap cases where the necessary bound survives
  but no key exists; they remain UNKNOWN, not falsely called compatible.
- 64 degree-17 random fixtures, 192 rows, check literal ranks, initial-key
  independence and reversal/complement, including adjacent repeats.
- 16 full-length 83-card positive plants use 30 selectors. All satisfy the
  bound. Their forced full supports are 21–25 ranks, illustrating that it is
  a lower bound, not full selector recovery. Fifteen plants cover all 83 raw
  labels; plant 4 covers 82. That coverage limitation is retained, with no
  replacement or full-key recovery claim. Every plant uses all 30 selectors.
- Eight exact boundary pairs recover forced support {1,...,30} versus
  {1,...,31}, with opposite frozen cap-30 decisions. The full deck is degree83;
  their 61/63-cell streams are explicitly mechanical fixtures, not analysis
  corpora. No adjacent doubles occur in these boundary streams.
- All 32 global target renamings preserve every complete repeat-code stream,
  bound and decision. They preserve raw equality/copy/overlap structure and
  are invariance controls, not independent replications or statistical nulls.

No fitting/selection budget exists: one exact pass is applied identically to
target and controls. No retries, cap changes, timeouts or code repairs occurred.

## Independent audit and reproducibility

The producer uses previous-occurrence indices and distinct intervening-label
sets. The checker imports no producer: a recency list of already seen labels
gives the ranks, while a separate position-table implementation regenerates
all plants and verifies full mechanics. A backwards scan reconstructs the
immediately preceding occurrence at every target event. Every certificate
interval/card/label set/rank is checked from original coordinates. All 474
forced cells, 31 certificate ranks, calibration cases, controls and hashes pass.

```text
uv run --no-project python -B experiments/endpoint_support/run.py
uv run --no-project python -B experiments/endpoint_support/check.py
uv run --no-project python -B verify.py
```

The result and audit writers refuse to overwrite originals. The producer also
records hashes of the three historical reference notes it read; the supplied
paths remain read-only. Reproduction of that reference-provenance hash check
requires those notes, but no historical implementation is imported or executed.
The mathematical bound/certificate depend only on the stated model and current
canonical corpus, not on the historical notes' conclusions.

- Result SHA256: `2337352931819f1d8c239284a4a1d71c3937cb94fc1fd689809fa49a20c3c3c2`.
- Independent audit SHA256: `6e548275ba9cb5085ce4ed772251a7753dea1e540bd642a8e76dcf2fbe568d78`.
- Independently matched preflight object SHA256:
  `5fc26d7182c2c3bd52ed5df3bd25411dc7e703541e824228792f5856abb99278`.

The human-readable certificate's 31 rows are separately compared with the
audited JSON artifact and match exactly. After the reviewed N39 ledger addition
and ledger-only manifest update, `verify.py` passes 14 tests, 24 pinned files
and 53 scoped entries. This verifies baseline consistency, not decryption or
the unreviewed claims of old reports.

## Full solution audit

| Required deliverable | Evidence/status |
|---|---|
| Historical mechanism/key decoding all nine panels | No candidate key or mechanism identified. NOT ACHIEVED. |
| Independently meaningful complete plaintext | No characters or language recovered. NOT ACHIEVED. |
| Independent solution replay/distinguishing predictions | Exact bound/certificate audit only, not a solution forecast. NOT ACHIEVED. |

The useful progress is eliminating a concrete deterministic endpoint-move
interpretation without plaintext alignments or a failed optimizer. This does
not license a blanket ban on endpoint families or identify any surviving model
as historical. Further research remains possible; there is no overall blocker.
