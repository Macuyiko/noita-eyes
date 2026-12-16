# N11 — public artifact traceability and storage codec

**Observed: shared image content and exact published-table agreement.
Original game-build authentication remains unresolved.**

## Visual artifacts

Both public Noita Wiki PNG composites are pixel-identical to the supplied WebPs
at their full extents under all three preregistered definitions: decoded RGB,
RGBA composited on white, and grayscale<128. Every differing-pixel count is zero.
This supports shared artifact content, not independently observed game outputs
or a proven direction of copying.

Wiki file pages viewed through web tools attribute the composites to
**LydianLights**, uploaded 1 April 2022. The two historical-page acquisition
requests failed with HTTP 403 and are retained in receipt.json; **no corresponding
HTML snapshots were cached**. Five of seven fixed acquisitions succeeded.

## Published integer table

The original Xkeeper0 gist, hosted with timestamp 2021-04-29T04:55:56Z, and its
public mirror have identical bytes and Git blob SHA-1
`6f06d4ca0e213bf4ec6cc89d33f358957a5f32a0`. These two copies count as **one
source**, not independent corroboration. Downloaded PHP was never executed;
only literal constants and section boundaries were parsed.

Two separately implemented arithmetic decoders reproduce all nine panels from
**150 64-bit words**, containing **3,194 tokens = 3,108 glyphs + 86 row ends**.
Combine each pair as low32 + 2^32×high32, remove one trailing base-7 zero,
and map remaining digits 1..6 to tokens 0..5. Every discarded digit is zero;
all original pairs re-encode exactly using the original payload lengths.
Decoded rows and all 1,036 triangle values match the unchanged canonical corpus.

Thirty-two seeded random-payload recoveries pass. Focused codec counterexamples
represent triangle values [124,124] and [0,0], demonstrating that this storage
codec alone does **not** force the observed 0..82 alphabet or absence of adjacent
duplicates. This is a capacity argument, not a cryptanalytic significance test.

## Reproduce and provenance

```text
uv run --no-project python -B experiments/input_provenance/prepare.py
uv run --no-project --with pillow python -B experiments/input_provenance/run.py
```

Preparation verifies cached bytes and retains recorded HTTP failures without
retrying them. Validation is offline once successful artifacts are cached.
results/input_provenance.json has SHA-256
`ff48b4911c7513f3b04d1f453b2abc5b9286048d2f949a9425fb9535ab127b94`.
Exact source URLs, retrieval metadata and byte hashes are in resources/receipt.json;
input/code/protocol hashes are in the report. Attribution/licensing cautions
are in resources/SOURCES.md. Corpus coordinates are zero-based, header-inclusive,
half-open; source-word and token indexes are separately named.

No original executable hash or original extraction trace was supplied. Hosted
metadata does not authenticate a game build. No encryption mechanism, key,
plaintext, language or author intent is recovered. All targets were previously
inspectable; this is not a blind historical discovery or another analysis corpus.
