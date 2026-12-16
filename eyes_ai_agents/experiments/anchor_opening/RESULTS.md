# An exact shared-prefix fit for adjacent fixed anchors

One common arbitrary deck and a fixed map of 37 scattered read slots to
adjacent swap anchors replay the first 26 cipher cells in every panel. This
holds for two anchors with either header framing and for three anchors
with raw 0 external. Each fitted 26-cell key fails on the next cell in at
least one panel. The prefix fit supplies no plaintext or recovered key.

The rule emits the card at a read slot, swaps it with that slot's fixed
anchor, and rotates the entire deck right by one. The anchor candidates
are 0 and 1, or 0, 1, and 2. The scattered read set excludes every used
anchor's landing slot, so doubles are structurally impossible. This is
an explicit premise of this test. No plaintext alignments were imposed.

## Shared opening results

| Anchor count | Reset before | Depth 3 | Depth 12 | Depth 26 | First failed raw index across panels with the depth 26 key |
|---:|---:|---|---|---|---:|
| 2 | 0 | Fit | Fit | Fit | 26 |
| 3 | 0 | Fit | Fit | Unrun after planted cap | — |
| 2 | 1 | Fit | Fit | Fit | 27 |
| 3 | 1 | Fit | Fit | Fit | 27 |

The common-prefix trie uses each shared history just once. The solver
tracks a card only where a remaining read can emit it. Positions at the
shared root are all distinct. Tracking proceeds in a frame that rotates
with the deck, with each edge performing only its selected transposition.
A satisfying assignment extends to a full 83-card permutation and is
checked by literal forward decoding. The independent replay instead keeps
positions in the physical frame and applies slot permutations directly.

The tiny oracle agrees on all 48 cases against exhaustive enumeration of
2,160 key choices. Fifteen cases are infeasible, including controls that
preserve every within-panel repetition. The planted 83-card controls
preserve the target's prefix branching and carry known physical keys.
The raw-0 three-anchor depth 26 control reached search at 6.66 seconds
before timing out. All other original depths and framings reached search
and returned auditable keys. Original stage budgets were 8, 15, and 25
seconds per solve with 16 workers.

All 1,036 symbols were loaded from the sole corpus, with explicit prefix
slices for the fits and the remaining cells used only for frozen-key replay.
All target data were previously exposed. Coordinates are zero-based and
header-inclusive. The [result receipt](result.json) and [independent replay
audit](audit.json) give input/code hashes, witnessed roots and policies,
solver log hashes, and failure coordinates in panel order.

## Longer gate

The two-anchor raw-1 search was extended to a fresh 42-cell planted control.
It entered search after 6.34 seconds and finished UNKNOWN at the 45-second
configured limit, after 515,107 branches and 19,750 conflicts. Per the
[extension plan](EXTEND_PLAN.md), the 42-cell target and both 64-cell cases
were left unrun. The cap supplies no exclusion. [Extension receipt](extension.json)

```text
uv run --no-project --with ortools==9.15.6755 python -B experiments/anchor_opening/run.py
uv run --no-project --with ortools==9.15.6755 python -B experiments/anchor_opening/audit.py
uv run --no-project --with ortools==9.15.6755 python -B experiments/anchor_opening/extend.py
```
