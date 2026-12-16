# N16 — no whole-book plaintext under the six fixed static-map hypotheses

**Exact narrow rejection. No plaintext, language or historical cipher recovered.**

The pinned public localization snapshot contains 63 English fields selected
by the frozen key-substring rule (`book` or `tablet`), including titles and item
descriptions. Under all three fixed normalizations and both shared header
policies, **every panel has zero full-length, prefix-compatible fields**.
No global map or source assignment survives; no suffix/key is selected.

Only four panel/field combinations pass the length constraint at all:

| Mode/header | Panel | Source key | First contradiction at full positions |
|---|---|---|---|
| letters/h0 | W2 | bookdesc02 | symbol32 at[8,16] would mean both `b` and `r` |
| letters/h1 | W1 | bookdesc02 | symbol66 at[1,12] would mean both `t` and `n` |
| letters/h1 | E5 | itemdesc_book_music_c | symbol2 at[6,10] would mean both `h` and `y` |
| space/h1 | E5 | itemdesc_book_s_b | symbol5 at[2,19] would mean both `r` and `n` |

All other field/panel pairs have the wrong complete normalized length. In
particular, this source pool does not supply even one length-compatible E1
field under any frozen hypothesis. Thus there is no need to search global
joins; each real/control run records zero join nodes, not a timeout.

## Exact scope

This tests entire selected English localization fields from ONE snapshot,
one character per included ciphertext symbol, and a globally static homophonic
map. It does not test excerpts, concatenations, other editions/translations,
other normalization/header rules, variable-length encodings or dynamic ciphers.
No cropped quote, inherited crib, letter guess or old merged key was used.
Do not expand the field filter or crop text after seeing these outcomes.

For h0 all 1,036 symbols participate. For h1 the nine position-zero symbols
are explicitly excluded by hypothesis, leaving 1,027 body symbols; h1 could
never complete the full solve goal without separately recovering header roles.
All corpus coordinates remain zero-based, header-inclusive, half-open; source
position for h1 is full_position−1. The training suffix split uses the original
full-position floor(2*n/3), so all regimes reserve 348 evaluation symbols.

## Mechanics and controls

Before target fitting, 32 tiny exhaustive joins and tests of CSV quoting,
embedded newlines, UTF8/normalization, non-injective maps, length checks, UNKNOWN
map entries, join caps and suffix-leakage invariance pass.

Eight synthetic full-length mechanics plants pass all six preprocessing cases
(48 cases, **not 48 independent plants**), with exact planted maps/assignments
and 348/348 frozen suffix predictions each. These plants test exact search
mechanics, not natural-language recognition or game-source authenticity.
Four negative pools are correctly rejected. No synthetic fixture replaces
data/corpus.json as the analysis corpus.

All eight per-panel-renaming controls per hypothesis also have zero local
candidates. This is expected: individual-panel source conflicts depend only
on within-panel symbol equalities, which these controls preserve. Therefore
the controls supply **no distinctive statistical separation** here; the result
rests on explicit length/equality contradictions, not a significance claim.
The fixed-label rule preserves E1's first 24 body-label set and the common
two-symbol opening at full [1:3]; it does not preserve every longer literal
opening/copy across all message families. This limits positive inference from
that control policy and does not affect the stated local contradiction proofs.

The independent checker imports no fitter. It verifies the source Git blob,
filter and normalizations, checks every real/control conflict by grouping equal
symbol positions rather than the fitter's streaming assignment, regenerates
plants/controls, and independently enumerates mechanical source assignments
and all 16,704 synthetic suffix predictions. No target witness is present.

## Source, exposure and reproduction

- Hosted source: vexx32/noita-data, commit
  `7b6eca945caa3f2fad7f759142cdd44033d80e5b` (March 2023).
- translations/common.csv Git blob:
  `538ab36fc2304fd1f9040406acff17c40f30b062`.
- Downloaded 1,391,047-byte source SHA-256:
  `85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a`.
- Exact URL, response metadata and attribution: resources/receipt.json.

This public extraction is not authenticated against an original owned game
build and does not establish authoring chronology. Game text is attributed to
Nolla Games and the hosted extraction to vexx32/noita-data. No redistribution
license was established here; review permissions before redistributing cached
text. Normalization/source-selection rules were frozen before viewing values.
The entire target and earlier source guesses were previously exposed; this
is retrospective, not an untouched historical holdout or source discovery.

```text
uv run --no-project python -B experiments/book_source/prepare.py
uv run --no-project python -B experiments/book_source/test_engine.py
uv run --no-project python -B experiments/book_source/run.py
uv run --no-project python -B experiments/book_source/check.py
```

- results/book_source.json SHA-256:
  `1c68f08a5074dc1a14ed11a4a80cc3e51f3396347988cad388be29b6103b65ba`.
- results/book_source_audit.json SHA-256:
  `dde9846ca2daccb993d14b53df8c6793308fb6e86a2233f8e35e9b091f08e067`.

Exact input/code/protocol/source-pool/planted-map/frozen-key hashes are retained.
The full historical mechanism/key/meaningful-plaintext objective is unfinished.
