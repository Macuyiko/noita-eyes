# Frozen recursive-packet recipe with a small numeric deck key

## Motivation and exposure

A third-party practice-puzzle account supplies a fully specified 83-card
recursive packet shuffle:
https://raw.githubusercontent.com/mvelzel/eye-vibe/main/practice-puzzles/10-sdlwdr-05-recursive-chunks.md

This is NOT an authenticated Noita mechanism, author hint, recovered plaintext
or key. Its useful content is an executable reversible recipe, not its source
text. The account describes a revised community exercise, not the Eye Messages.
Ledger B03/H01 and the relevant archived JOKER_WITHHELD_ADMISSION_RESULT.md were
consulted: the prior parked two-joker search failed admission and supplies no
exclusion of this distinct fixed packet recipe. No archived code is imported.

## Exact model and key

For each panel reset a deck of 83 labels to
deck[position] = a*position+b mod 83, where 1<=a<=82 and 0<=b<=82.
There are exactly 6,806 keys, in ascending (a,b) order. At each position:

1. Plaintext index k is the current rank of the observed ciphertext card.
2. Emit k, restricted to 0..41 (42 values), including the first panel symbol.
3. Split the deck into successive packets of widths k+1, k+2, k+3, ...,
   truncating the final packet at deck end. Reverse packet order while
   preserving order within each packet.

Equivalently shuffle(deck,w) = shuffle(deck[w:],w+1) + deck[:w], stopping when
len(deck)<=w. There are no free per-letter operations or fitted exceptions.
This recipe is reversible for a known key; after every emitted card its new
rank is 82. Thus ranks 0..41 automatically forbid adjacent equal ciphertext.
The 42-value cap is frozen from the practice recipe before testing Noita and
is a hypothesis, not an established Noita plaintext alphabet. No language,
letter mapping, source text, header role, or plaintext equality is assumed.

Falsifier: no key satisfies this cap on the fixed training prefixes. This
excludes ONLY this recipe, cap and affine-initial-deck scope, not unknown
arbitrary decks, other alphabets, emission timing, or the wider deck family.

## Split, controls, recovery, budget

Load and validate all 1,036 canonical symbols from data/corpus.json. Use the
first floor(2*length/3) header-inclusive cells of each panel for training;
remaining suffixes are retrospective evaluation. Every cell and existing
alignment was previously inspected. There is no blind historical holdout.

Exhaust all 6,806 keys on training, rejecting a key at its first rank >=42.
Freeze the lexicographically first survivor before decoding the suffixes. Do
not select among survivors by suffix quality. Report every training survivor
and selected key hash, all failure coordinates, and any frozen suffix failures.
No survivor means no frozen prediction is available. Numeric ranks are not
plaintext meaning. Exact replay alone would still not identify a historical key.

Before real fitting, generate eight planted full-length nine-panel corpora
with random affine initial keys and ranks in 0..41. Require recovery of the
planted initial key, exact frozen suffix rank predictions, and independent
forward replay. At least one full 83-label ciphertext alphabet must be present
in each plant; no adjacent doubles are allowed. Synthetic data are calibration,
never a substitute analysis corpus. Also check all 83 shuffle permutations
and the emitted-card-to-last invariant independently.

Apply the same full 6,806-key fitting and selection budget to 32 GLOBAL random
label-permutation controls of the real corpus. These preserve all within- and
cross-panel equality patterns, literal shared contexts up to the same uniform
renaming, no-double structure, lengths, and overlapping-window dependencies.
They disrupt only numeric-label order, the very hypothesis being tested.
Control counts are descriptive specificity checks, not a discovery p-value.
One affine global relabeling must preserve feasibility (and its known key
transformation must preserve planted decoded ranks).

One recipe, one cap, one split, no hyperparameters, no language ranking, no
post-hoc key expansion. Seed 2026102704; eight plants use seed+100+i, controls
use seed+400+i, affine invariance uses (s,t)=(7,13). Standard library only.
Stop after recovery, real fit, controls and independent replay/audit. Record
exact corpus, code, protocol and key hashes, coordinates, result and scope in
results and ledger.csv. A recovery failure stops real fitting; timeouts and
UNKNOWN cannot become exclusions. Key description uses log2(6806) bits plus
the complete recipe/cap/selection policy; an eventual language mapping would
be additional cost and evidence, not a free interpretation.
