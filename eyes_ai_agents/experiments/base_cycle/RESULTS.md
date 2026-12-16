# N40 — a cap-30 base/top-swap deck needs a short output cycle

**Under the stated base-plus-one-top-swap model, position 0 must lie in a
base cycle of length at most 31.** The training ciphertext contains nearest
repeats at every gap 2..32. If the output cycle had length at least 32, these
31 gaps would require 31 different selectors, contradicting the frozen cap30.

The result and all source certificates are independently verified. No initial
deck, historical base, plaintext, language or character map is recovered.
Surviving cycle lengths 1..31 are UNKNOWN, not compatibility witnesses.

## Exact scope and proof

Each cell applies one fixed common base permutation f of positions, swaps
positions 0 and h, then emits the top card. At most30 selector positions h are
used globally. Arbitrary initial decks, even different ones per panel, are
allowed. No other updates, state-dependent base, duplicate labels or special
first-cell operation. This is a cipher hypothesis, not a developer clue.

After a card is emitted it occupies position0. Let r be the length of 0's cycle
under the FORWARD position map f, and d the gap to the next occurrence of that
same card. If d<=r, then before output it occupies f^d(0): at each intermediate
step it neither reaches position0 nor is selected, so no intervening top swap
can move it. At d=r its required selector is0. The positions f^d(0) for
d=1..r are distinct. Thus the number of distinct observed nearest-repeat gaps
at most r lower-bounds the number of selectors for EVERY possible initial deck.

Training forces all31 gaps 2..32, excluding r=32..83. In particular a full
83-cycle base, including full-deck rotation in ANY unknown card ordering,
cannot satisfy this deterministic cap. This is NOT a claim about group order,
all base cycles, reserve-only rotations, homophonic selectors or multiple swaps.
A base fixing output position0 remains outside this exclusion.

N09's affine-base/identity-initial-deck/cap42 exclusion is preserved unchanged.
N40 does not rescue it or expand its evaluated key after the fact; this is an
arbitrary-base necessary theorem under the separately frozen cap30. The old
read-only shared-order note uses reserve rotations and supplied equal-operation
motifs. None of those plaintext hypotheses or old executable code is used here.

## Corpus and frozen evaluation

All1,036 canonical symbols are loaded from the sole analysis corpus
`data/corpus.json`, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based/header-inclusive/half-open. The first floor(2*n/3)
cells of each panel,688total, decide the frozen cap30 test. All target data had
already been exposed; the remaining348cells are retrospective diagnostics,
not a blind forecast or new gate. No key or language fitting occurs.

| Output-cycle length r | Distinct training gaps <=r | Distinct full gaps <=r | Frozen cap30 decision |
|---:|---:|---:|---|
| 31 | 30 | 30 | UNKNOWN necessary bound |
| 32 | 31 | 31 | Excluded |
| 83 | 58 | 79 | Excluded |

There are240 training repeat events and474 full events. The result retains
every event's raw card, preceding occurrence, gap and complete raw interval;
every bound r=1..83; and a31-gap certificate for each excluded r. The r32
certificate alone suffices for all larger r. These overlapping certificates
are not52 independent replications. A survivor does not establish feasible
initial decks, an active set, a shared key or any plaintext.

## Calibration and independent audit

All frozen checks pass, with producer and checker agreement BEFORE target work:

- All24 degree4 bases ×24 initial decks ×4^5 input sequences:
  589,824 mechanical cases,147,456 for each possible output-cycle length.
  Every supplied input selector is recovered, including0 and adjacent repeats;
  937,152 eligible repeat cells satisfy the orbit-power identity and bound.
- Sixteen full-length83-card plants using30 selectors: eight arbitrary bases
  and eight full83cycles. True output-cycle lengths are
  41,65,29,24,26,14,32,81,83,83,83,83,83,83,83,83. Every true cycle survives
  its own cap30 bound and every selector is mechanically decoded exactly.
  Raw coverage80..83 is recorded without retries; this is supplied-key
  mechanics, not unknown-key recovery or a full-coverage admission claim.
- Eight exact boundary pairs force30 versus31 distinct eligible gaps under an
  83-cycle. These are necessary-bound boundary fixtures, NOT cap30-compatible
  plants: their complete input sets also include setup selectors.
- All32 global raw renamings preserve complete gap/bound/decision structure.
  They preserve equality/copy/overlap dependencies and are invariances, not
  statistical nulls or evidence favoring a surviving mechanism.

The producer uses card lists and prior-index dictionaries. The checker imports
no producer: forward position tables regenerate mechanics; backward searches
reconstruct preceding occurrences from raw coordinates; direct orbit powers
verify supplied-key selectors. Every event, all52 exclusion certificates,
all83 bound entries, all calibration/control hashes and decisions agree.

No optimizer, timeout, retry, parameter change or code repair occurred. The
target key/hash are null. No plain-language score or supplied alignment enters.

## Reproduce and bindings

```text
uv run --no-project python -B experiments/base_cycle/run.py
uv run --no-project python -B experiments/base_cycle/check.py
uv run --no-project python -B verify.py
```

Original result/audit writers refuse overwriting. Reports bind all code,
protocol and corpus hashes. The mechanical preflight was independently compared
before evaluation and rerun for the recorded result and separate audit.

- Preflight object SHA256:
  `69556e13b6fcc940c30f53e62f60b2257aa7199a8e7c4c90fe55b9bd3cf55a78`.
- Result SHA256:
  `bfe33687148c612e0b8e060464b8ab7cbee94dd80dd3559a0def1c4349c9f5de`.
- Audit SHA256:
  `87c30afd08030da1079bf61a895ff4cbb6ca2ad44844bb3e07626fdb7b3028ad`.

After the reviewed N40 ledger addition and ledger-only manifest update,
`verify.py` passes14tests/24pinned files/54scoped entries. This checks baseline
consistency, not decryption or the correctness of unreviewed old reports.

## Full solve audit and next direction

| Required deliverable | Evidence/status |
|---|---|
| Complete historical mechanism/key for all nine panels | No identified base, key or cipher. NOT ACHIEVED. |
| Independently supported meaningful full plaintext | No letters or language recovered. NOT ACHIEVED. |
| Independent solution replay/distinguishing predictions | Exact conditional bound audit only. NOT ACHIEVED. |

This narrows base/top-swap construction space without guessed plaintext. It
suggests investigating a base that fixes position0 and cycles reserve positions,
not searching excluded full-deck rotations. That surviving model still needs a
new calibrated recovery method; survival is neither historical evidence nor a
reason to assume it is correct. The complete solving goal remains active.
