# N12 — published word boundaries are greedily reconstructible

**Exact serialization compatibility; no encryption mechanism recovered.**

Of four frozen recipes, only **left-to-right maximal packing with cap
2^64−1** matches the 29 published words in E1/W1. Frozen without refitting,
it matches **all 121 words** in the remaining seven panels, including every
21/22-digit boundary and short terminal word. The signed-cap and right-to-left
recipes each match zero complete panels. The exact scope is these four rules;
this is not a cipher-family exclusion or a historical authorship claim.

For each next token t, append digit t+1 to an MSB-first base-7 payload. Keep
appending while payload×7 <= 2^64−1. Otherwise finish the previous word with
its one trailing zero and start a new word. This reproduces all 150 original
[low32,high32] values from the known glyph/delimiter stream **without supplying
the published chunk lengths**. N11's re-encoding had used those lengths; N12
predicts them. The reconstructed stream contains all 3,194 storage tokens from
all 1,036 canonical symbols plus the verified row layout.

## Capability and controls

- All 32 planted full nine-panel sets recover their unique generating recipe
  on E1/W1 and exactly predict the remaining seven panels. All token streams
  decode back exactly. All four recipes get eight plants and equal budgets.
- Two declared negative tables (mixed signed/unsigned recipes and one token
  per word) produce no training survivor, rather than a forced nearest match.
- None of 32 globally renamed canonical corpora matches even both training
  panels' original boundary patterns under any of the four recipes. Renaming
  preserves all symbol equality/copy structure and row layout. This is a
  sensitivity check, **not a p-value or independent source corroboration**.
- A separate implementation parses the constants independently, rebuilds raw
  glyphs from the canonical values with explicit triangle formulas, and chooses
  maximal chunks by power-sum enumeration rather than streaming accumulation.
  It verifies all target predictions, plants, negative and renaming controls.

The independent checker's initial run hit Windows' default cp1252 decoding of
the UTF-8 raw transcription. Explicit UTF-8 fixes that I/O error; no packing
model, parameter, split, target or outcome was changed.

## Reproduce

```text
uv run --no-project python -B experiments/storage_boundaries/run.py
uv run --no-project python -B experiments/storage_boundaries/check.py
```

- Report: results/storage_boundaries.json, SHA-256
  `8f59e1e28a82e8ff3a4e07b12194353e29e52c15f5d9f4a139a2c294108b96dd`.
- Independent audit: results/storage_boundaries_audit.json, SHA-256
  `502a2090e3fed3b0d89f723bde671393729ae2882ede6880bae4e261b3760e66`.
- Frozen four-rule parameter SHA-256:
  `04c41356ba7fb26df45c4d3b1bc7e54934ebc492b9399cd4288923a6170ff2cb`.
  No encryption key is fitted or claimed. Exact input/code/protocol hashes
  are retained in the report; independent-checker hash is in the audit.
- Canonical positions: zero-based, header-inclusive, half-open. Storage-token
  and word indexes are separately named. The analysis corpus is unchanged.

## Interpretation and stop

The constant table, including its variable word boundaries, is exactly
reconstructible under an ordinary overflow-limited serialization rule. An
extra boundary-selection key is unnecessary to explain this artifact. This
does not prove the historical author's implementation or exclude every
possible covert interpretation. Do not expand storage variants after this
match or promote it into encryption/key recovery.

The full target data and source lengths were already exposed. This split is
retrospective, not an untouched historical holdout. Original-build provenance
remains unauthenticated. Mechanism, encryption key, meaningful plaintext and
language remain unrecovered; the full puzzle-solving goal is unfinished.
