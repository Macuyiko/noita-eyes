# N38 — coordinated assignment fails the recovery gate

**All eight fresh plants fail exact key recovery.** Every fit finishes its frozen
8 restarts × 1,000 block proposals. Selected keys match only 2–5 of 83 normalized
positions (including both fixed anchors) and use 75–80 training increments,
not the required at most 26. No Noita, translation, language or control fit ran.

The complete independent replay passes. This verifies the recorded failure;
it does not turn it into a solution or a cipher-family exclusion. N36 and N37
remain unchanged. There was no full-fit timeout, source replacement, seed retry,
post-evaluation parameter change or repaired recovery gate.

## Model, source and exposure

The model is the same deterministic-increment ciphertext-feedback hypothesis:
one arbitrary permutation q of 83 positions, previous raw label reset to 0 in
each panel, and 26 distinct nonzero plaintext increments. It is not established
as Noita's mechanism or language. The new method exactly assigns the positions
of up to eight mutually nonadjacent raw labels, then accepts only strict
increases in the original entropy product. See `PROTOCOL.md`, `FIXTURES.md` and
`DERIVATION.md` for the frozen choices and mathematical limits.

Eight disjoint, fresh 1,036-letter passages use normalized offsets
419000 + 1200*i in the cached English source. All are available in the
431,462-letter normalized resource. All eight full corpora AND training prefixes
cover every raw label. No missing-label key entry is silently completed.
English is a calibration hypothesis, not an inferred Noita language.

Panel lengths are 99,103,118,102,137,124,119,120,114. The first floor(2*n/3)
positions of each panel provide 688 fitting cells; the other 348 cells are
evaluation only. All positions are zero-based, header-inclusive, half-open.
Suffix differences retain their actual preceding ciphertext at each boundary,
not a new reset. True keys, suffixes and source letters do not enter search.
The best training product selects one restart, earliest on ties, before any
truth or suffix diagnostic is computed.

All 1,036 canonical Noita symbols are loaded unchanged from `data/corpus.json`
for integrity and shape checks only. All target data were already exposed;
there is no untouched historical holdout or Noita prediction in this experiment.

## Preflight and exact algorithm checks

All preregistered checks pass before full fits:

- 64 positive-integer assignment matrices of sizes 2–6 and 16 of size 8 agree
  with complete permutation oracles and both exact DPs, including tie rules.
- 100 graph/key fixtures and 600 simultaneous assignments verify conditional
  product separability and literal full histograms. All 16 internal-edge
  negatives are rejected, not fitted with invalid factorization.
- 32 short fits, 864 proposals total, independently replay all matrices,
  assignments, histograms, decisions, counts and complete stream digests.
- A separate 3×7 fixture uses exactly 21 proposals. A zero-second safety limit
  preserves UNKNOWN with zero work; the absent-label negative fails admission.

The producer uses a forward subset DP over weighted directed edges. The checker
imports no producer/fitter/DP; it uses a backward memoized DP and explicit raw
edge occurrences. Proposal products are exact integers. The checker verifies
each optimum against the literal affected-edge weight, and independently
recomputes the entire actual entropy histogram before accepting or rejecting.

Laplace 1 affects only proposal construction. Acceptance compares original
`prod(n_d**n_d)` values, rejects ties and permits no downhill moves. No support
penalty, temperature, alternate start or language score is added.

## Complete frozen outcomes

| Plant | Selected restart | Correct q positions /83 | Training support | Suffix hits /348 | Truth–selected training gap (nats) | Truth–selected suffix gap (nats) |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 6 | 3 | 78 | 346 | 788.802 | 476.553 |
| 1 | 7 | 3 | 75 | 330 | 797.202 | 498.274 |
| 2 | 3 | 5 | 78 | 334 | 788.388 | 479.393 |
| 3 | 6 | 3 | 76 | 324 | 774.496 | 468.850 |
| 4 | 1 | 3 | 75 | 334 | 813.250 | 450.812 |
| 5 | 5 | 4 | 76 | 338 | 775.050 | 458.694 |
| 6 | 7 | 2 | 76 | 319 | 785.447 | 493.285 |
| 7 | 5 | 2 | 80 | 340 | 780.252 | 476.132 |

The known keys use 22–25 training increments and outscore the selected keys on
both splits. This oracle diagnosis was preregistered, uses already frozen
selections and supplies no rescue key or search input. It does not prove global
optimality or uniqueness of truth.

All selected suffix memberships exceed 90%, but the training support covers
75–80 of 82 possible nonzero increments. Such broad support is NOT recovered
key accuracy or plaintext prediction. Every plant fails BOTH exact q recovery
and the support cap. No membership score overrides those failures.

Across all 64 restarts:

- 64,000 proposed blocks, all of size 8;
- 16,384,000 DP states and 65,536,000 transitions, exactly the stated maxima;
- 1,447 strict accepted moves: 812 moving 2 labels, 373 moving 3, 156 moving 4,
  68 moving 5, 30 moving 6, 7 moving 7 and 1 moving all 8;
- every restart's initial/final key and product, block/acceptance histograms,
  work counts and complete ordered proposal-stream digest are retained;
- recorded producer wall time 25.815739 seconds, with no incomplete restart.

Thus coordinated changes really occurred, but they did not recover the plants.
The result does not measure every independent set, every block permutation's
original entropy optimum, a global escape barrier or runtime to recovery.
Proposal counts are not effort-equivalent to N36's swaps, and its plants differ;
no matched claim of superior/inferior performance is made from the two tables.

## Independent audit and invariance controls

The checker regenerates all source passages and encryption with a physical
wheel. It replays every one of the 64,000 frozen proposals, including all
65,536,000 exact assignment transitions, raw-independent blocks, conditional
optima, literal affected-edge products, full entropy histograms, strict decisions,
restart selection and ordered digests. All agree. It also rechecks all preflight
fixtures, source/key hashes, coverage/admission, split boundaries, truth gaps,
suffix counts, work bounds and all recovery decisions.

All 128 global raw-renaming controls fix reset label 0. Complete physical-wheel
plaintext replay, raw-stream inversion, increment-bin permutation and exact
entropy invariance pass. These are structural invariance checks, not statistical
nulls, optimizer-trajectory equivariance or positive evidence about Noita.

The audit imports no old framework or executable dependency. The old workspace
is untouched. The independent report does not overwrite the producer's original
pending-audit status string.

## Reproduction and bindings

```text
uv run --no-project python -B experiments/independent_assignment/test_engine.py
uv run --no-project python -B experiments/independent_assignment/run.py
uv run --no-project python -B experiments/independent_assignment/check.py
uv run --no-project python -B verify.py
```

Writers refuse to overwrite original preflight, result and audit files. Replays
can be performed in a separate copy without those output files; do not delete
or replace the original outcomes to rerun a selected fit. The reports bind all
producer/checker/fixture/protocol code and source inputs by SHA-256.

- Canonical corpus: `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- English source: `922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
- Normalized letters: `3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331`.
- Preflight: `2010ae4b6a78f7ad199cf6d0f50a96bad89db6f830242c18ed596b0ce24cfc75`.
- Result: `704fd969bdeea2df6c111b4ed5938f5c7c188c5434569832c31f587c37ba119b`.
- Independent audit: `340017dc2663b26b3edcbd50cb51e3dfae94c857da41a9e64a7004257b44a7b5`.

Original N36/N37 result and audit hashes are checked unchanged by the new audit.
Per-plant raw/source/key, prefix, canonical true key and selected key bindings
are in the result, not substituted with a benchmark or partial Noita corpus.

After N38's ledger addition and ledger-only manifest update, `verify.py` passes
14 tests, 24 pinned files and 52 scoped ledger entries. This is baseline
integrity, not decryption verification or revalidation of historical reports.

## Full objective audit

| Requirement | Actual evidence/status |
|---|---|
| Historical mechanism/key decoding every cell of all nine panels | No Noita fit or recovered key. NOT ACHIEVED. |
| Independently supported meaningful full plaintext | No Noita plaintext or language established. NOT ACHIEVED. |
| Independent solution replay and distinguishing predictions | Complete synthetic optimizer replay only, no solution forecast. NOT ACHIEVED. |

This capability experiment is complete, but the solving goal is not. Its failed
gate bars applying this method to Noita. Another research step needs a
substantively different recovery method or independent construction information,
not extra seeds, blocks, smoothing or gates selected to rescue this run.
