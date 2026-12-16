# Literal83-character moving alphabets: no coherent selected decoding

This was a complete decoding attempt with digits/punctuation and larger
alphabets, not an assumed26-letter cap. All82constant nonzero shifts were
tested with initial card order0..82 and both first-cell framings. Each decoded
card label was rendered under one of two fixed83-character lookup alphabets:
ASCII+32 or the [upstream BlurHash Base83 digit alphabet](https://raw.githubusercontent.com/woltapp/blurhash/712a47f946b98c30097eb1ada086ea00b18681ec/TypeScript/src/base83.ts).
The latter is a character-lookup hypothesis, not the ordinary image format
already rejected in N219. Neither lookup is established for Noita plaintext.

All eight prefix-selected EN/FI/profile outputs were inspected in full across
all nine messages. None yielded coherent text. Examples of the selected E1
openings include `HXnFT#a3.S@` and `Oe#M5:n3oZ`; isolated letter fragments are
not treated as words or evidence. Complete outputs and all scores retained.

| First-cell policy | Lookup | English-selected K | Finnish-selected K |
|---|---|---:|---:|
| h0ordinary | ASCII+32 | 10 | 68 |
| h0ordinary | Base83 | 26 | 31 |
| h1externalmetadata/resetbody | ASCII+32 | 10 | 68 |
| h1externalmetadata/resetbody | Base83 | 38 | 31 |

The selected decodings use82or83distinct input-card identities in their
prefixes. No alphabet cap filtered the search. Actual/control language scores
are similarly poor, sometimes exactly equal on a profile; minor advantages
do not establish meaning. A language ranking is not a proof that every other
candidate is meaningless. The arbitrary scrambled-initial-alphabet moving-
circle model remains open; no new key, language or plaintext is claimed.

## Procedure and checks

Literal decoder: find currentciphercardc, output its K-position predecessor,
then swap the two. Every panel resets to numeric initial order. English and
Finnish diagnostic character4gram models score uppercase views, including
digits/punctuation; Base83underscores are scored as spaces only. Full literal
outputs retain every original character and case. No fitted letter map,
deleting inconvenient symbols, keyword search or alternate order was used.

Each of actual/control/fourplants receives all656prefix scores (82K x2h x2
lookups x2languages). Freeze eight selected parameter profiles before replaying
their complete outputs and scoring reserve. State carries across the cutoff.
All inputs/resources previously exposed; this is retrospective, not blind.

Before actual, four supplied alphanumeric/punctuation plants cover both
lookups and framings, K17or59, seed258001. English prefix selection in the true
lookup/framing recovers all four correct shifts and every full plaintext,
including348/348reserve characters each (1392total). This validates only the
finite literal-key family, not arbitrary key recovery or actual language.

The N242copy/context/bigram control receives exactly the same procedure.
Controls are not independent samples or a statistical null; no p-value.
All1036sole corpus cells loaded. Training raw[h:floor2n/3):688h0/679h1;
reserved raw[cut:n):348cells. Raw0based/headerinclusive/halfopen; h1bodyindex
b=rawp-1. Both alphabets fully specified in PLAN.md; ASCII+32is exactly
chr32..114, not the entire printableASCII character set.

Independent checker replays allprefixes with card-position dictionaries rather
than list searches, recomputes both source/model normalizations and all3936
prefix scores through weightedCountergrams, validates all48frozen profiles,
fulloutputs/reserve/statecarry, supplied plants and exact key/input/source/code
hashes. Fresh auditPASS. It does not certify semantic readability.

The initial checker stopped on its upstream array parser (a quoted ] was
mistaken for the end of the array), then a length-check map()typo. Initial
checker retained; only checker implementations corrected. No producer result,
model, score, selected key or budget changed after evaluation.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/literal_moving83/run.py
uv.exe run --no-project python -X utf8 -B experiments/literal_moving83/check.py
```
Result SHA256e372a16c9c768c7bbd3b6c608657de6a65dbfef9bc50a9d137ee7b2cae5dab8c.
Exact per-profile keys/freezes, source/corpus/control/model/code hashes and all
outputs in result.json/audit.json. No general moving-alphabet exclusion.
