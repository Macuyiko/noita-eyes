# N12 — do published word boundaries add a construction clue?

## Motivation and model

N11 preserves 150 published words with mostly 21/22 payload digits, plus one
short terminal word per panel. It re-encodes using supplied lengths; it does
NOT explain those lengths. Test whether ordinary maximal 64-bit packing fully
predicts them, or whether the boundary pattern remains unexplained.

Exactly four candidates: consume a glyph/delimiter token stream left-to-right
or right-to-left, and require each encoded word <=2^63-1 or <=2^64-1. A word's
value is its ordinary MSB-first payload digits (token+1), followed by one zero
base-7 digit. Take the longest contiguous chunk fitting the cap. For right-to-
left partitioning prepend tokens to the chunk; do NOT reverse digits inside
the encoded word. Emit resulting words in original stream order.

No adjustable threshold, key, token remapping, padding change, row reset,
special case or model expansion after evaluation. Falsifier: any differing
boundary or encoded 64-bit word. This does not model encryption at all.

## Inputs and evaluation

Sole analysis corpus: data/corpus.json, all nine full header-inclusive arrays.
Use the raw transcription only for its verified symbol-to-glyph coordinate
layout and row lengths; rebuild every digit from the canonical corpus, then
add token 5 at row ends. Compare with literal published PHP constants parsed
locally without executing PHP. Check source hashes against the N11 report.
Do not use source word lengths when making the packing predictions.

Fit/selection: retain candidates matching every word of E1 and W1. Freeze the
survivors, then predict every word and boundary of E2,W2,E3,W3,E4,W4,E5. A
training mismatch is an exclusion of that EXACT packing recipe only. No
survivor means this test is negative; do not repair it. All target streams and
the published lengths were previously exposed; the split is retrospective,
not an independent historical holdout. No encryption/plaintext claim follows.

Coordinates: canonical positions zero-based, header-inclusive, half-open;
storage token/word boundaries are separately named, zero-based, half-open.
Record source/input/code/protocol hashes. There is no encryption key to hash;
the four fixed parameter dictionaries are hashed instead.

## Recovery checks, controls and independent audit

- For each of the four candidates, plant eight complete nine-panel token sets
  with random glyphs at exactly the original row layouts and row delimiters
  unchanged. Apply the same four-candidate E1/W1 selection budget and frozen
  remaining-panel comparison. Require planted rule survives and its held-out
  words match; ambiguous identifications remain ambiguous.
- Independently implement maximal partitioning by enumerating chunk values
  via powers of seven (not streaming overflow logic); require agreement on all
  real/control words, and exact decode recovery of planted token streams.
- Negative control: choose two synthetic source tables whose E1/W1 partitions
  jointly match none of the four candidates. Require empty survivor set, not
  forced nearest-fit. Construction must be explicit and reported.
- 32 global bijective renamings of the canonical 83 labels preserve all full
  panel equality/literal-copy structure, layout and no-double property. Apply
  the same four-candidate fit/selection to their rebuilt digit streams against
  the original boundary pattern; record boundary-only matches. These are
  sensitivity controls, NOT independent source observations or a p-value.

Budget: four candidates, 32 planted full sets, two declared negative cases,
32 global-renaming controls, seed 2026102711. No heuristic search or timed
UNKNOWN. If a greedy rule matches exactly, the source table is reconstructible
from the known stream under that rule; that does NOT prove historical author
intent, authenticated build origin or absence of every conceivable covert
channel. No storage-compatible rule is an encryption mechanism. Append ledger
entry and run python -B verify.py before presenting baseline claims.
