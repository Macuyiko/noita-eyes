# Restored-order omission: the Finnish source requires too many readings

**All7,780,714candidate body windows fail.** Neither fixed normalization of
the retained Finnish Grimm collection supplies even one panel passage under
the necessary two-readings bound. No alphabet ordering, rank map or plaintext
key has to be recovered to establish these contradictions.

| Source profile | Panels scanned | Candidate windows | Surviving windows |
|---|---:|---:|---:|
| Finnish letters | 9 | 3,593,285 | 0 |
| Same letters plus collapsed spaces | 9 | 4,187,429 | 0 |
| Total | 18 | 7,780,714 | 0 |

Each panel individually has zero candidates in each profile. No global
nine-passage join, shared-key search, solver timeout or source-prefix alignment
hypothesis is involved. The result does not need cross-panel key agreement:
even choosing different fixed order/rank maps for different panels would not
repair a local two-readings contradiction for this source/profile.

## Why at most two readings is necessary

The N156 model restores one fixed order q of83cipher labels before every
output, removes only the previous output, and decodes the emitted rank through
a fixed character map R. Multiple ranks may mean the same character, so
homophones and larger input alphabets are allowed.

If label c occupies original index i, removing one other label leaves its
index either i or i-1. Thus c can mean only **R[i] or R[i-1]**. A full-order
initial output also has rank i, so does not introduce a third reading. An
edge index may have only one legal reading. This lemma imposes no26-letter
limit or arbitrary source alphabet cap.

Consequently, any three occurrences of one cipher label must align to at most
two distinct source characters. Every rejected window here has three equal
cipher labels requiring **three distinct source characters**. This refutes
that candidate for every fixed q/R key. The bound is only necessary: a window
passing it would not establish an omission key or even a consistent ordering.

This differs from N270, which required a deterministic locally-injective
previous-cipher/input table and therefore did not cover homophonic rank
choices. The present test explicitly permits those choices. N156's blind
recovery failure and N242's incoherent English fit remain UNKNOWN_METHOD in
their own scopes; their optimizer outcomes are not used as exclusions here.

## Source and first-cell scope

The source is exactly N146/N250's retained Gutenberg45046 Finnish Grimm
collection, including front matter and all tales, under its unchanged
fi_letters/fi_space profiles. The historical lumikki discussion motivates a
candidate source, not established Finnish plaintext, a language choice or key.
No new tale, edition, word repair, normalization or selected excerpt was added.
This does not exclude other texts, translations/editions or representations.

The sole data/corpus.json is loaded in full:1036cells. The explicitly selected
payloads raw[1:n] contain1027cells; nine first cells are left unmodeled. This
does not require raw0 to be the initial feedback state. It permits an ignored
metadata cell, a full-order body start or arbitrary initial feedback. If raw0
instead encodes ordinary text, the rest of that source passage would supply a
tested suffix, so the condition is still necessary. No header semantics are
inferred. Raw coordinates remain zero-based, header-inclusive, half-open.

Normalized source_start aligns with raw1; a saved triple at payload indices
(i,j,k) corresponds to raw(i+1,j+1,k+1) and source positions
(source_start+i,source_start+j,source_start+k). Each certificate file is gzip
little-endian uint16: array index is source_start;0means survivor, otherwise
the value selects a1-based triple-constraint index. Every eligible source
start has a certificate; source interval end never exceeds the normalized text.

## Verification and limits

Before source evaluation,6561exhaustive tiny cases establish equivalence of
the triple condition and at most two characters per label;7776physical tiny
omission traces satisfy the bound. Two fresh full-shaped supplied-key plants
use37- and63-character input alphabets, arbitrary83-label orders and homophonic
rank maps. Every true start for all nine plant payloads survives the same
scanner. Deliberately demanding three readings of one label rejects a supplied
candidate independently of key choice. These are mechanical checks, not blind
key recovery, meaningful text recovery or a statistical null.

The independent checker regenerates both normalized sources from pinned raw
bytes, validates the hash/length of every certificate vector, and directly
checks every supplied three-character contradiction. It does not repeat or
trust the producer's sequential pruning/first-failure logic. Every survivor
would additionally be checked by complete per-label character sets. Supplied
plant keys decode physically via rank-threshold arithmetic instead of literal
list deletion; all18planted payloads and all candidate classifications are
checked. Global raw renaming preserves each constraint position set exactly;
this is invariance, not independent evidence or significance.

All source/target was previously exposed. This is complete passage consistency,
not an untouched test split, forecast or p-value. The scope excludes only
these source/profile/fixed-restored-order-omission conjunctions (and any model
with the same two-reading necessity for these passages). Persistent order
updates, changing rank maps, variable-length units and other mechanisms remain
outside. No third-reading-cap or richer-state variant was fitted afterward.

Corpus SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Raw source SHA256 `b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2`.
Result SHA256 `14ea8d5a332298a491c3f90c405e8abd24ab7846d0fee1148e3e99798d469092`.
Current source/normalized-input/code/plan, exact planted source/q-Rkey and all
certificate hashes are recorded in the result; checker/result hashes are in
audit.json. NumPy2.5.4 is shared array infrastructure, not a second file decoder.

```text
uv.exe run --no-project --with numpy==2.5.4 python -X utf8 -B experiments/omission_two_readings/check.py
```

Fresh audit PASS. No actual key, plaintext, language or solution recovered.
