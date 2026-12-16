# Conditional key-recovery observation for move-to-end rank models

This is a model-conditional derivation, **not a fact about Noita's cipher** and
not a decryption. It motivates a possible keyed-deck recovery experiment after
the fixed numeric-initial-order screen, rather than asserting that sorted
numeric initialization is historically meaningful.

Assume a panel resets to one shared but unknown ordering of 83 distinct cards.
The observed card's pre-update rank is the emitted code. The update moves that
card either to the front or to the back. A separate static code-to-letter map
is also unknown. All coordinates are zero-based and header-inclusive.

## Which emitted ranks depend on the initial ordering?

Let D be the number of DISTINCT other cards observed since the previous
occurrence of the current card. On a repeat, its pre-update rank is exactly:

- move-to-front: D;
- move-to-back: 82-D.

These repeated-occurrence codes do not depend on the initial deck. On a first
occurrence, let S be the number of distinct cards already seen in that panel
and R be the card's current rank among the initially ordered, still-unseen
cards. Its code is S+R (move-front) or R (move-back). Thus ONLY the first
occurrence of each card in each reset panel depends on the unknown initial key.

## Adjacent initial-deck swap has a local update

Suppose adjacent initial positions contain A then B, and swap only their order.
For each panel:

- If A appears before B (or only A appears), A's first-occurrence code rises
  by one. B's code, if it appears later, does not change.
- If B appears before A (or only B appears), B's first-occurrence code falls
  by one. A's code, if it appears later, does not change.
- If neither appears, no code changes.

This holds for BOTH move-front and move-back. No other first occurrence is
affected because no third card lies between adjacent initial positions; all
repeat codes are already initial-key independent.

Consequently one adjacent initial-key mutation changes at most one code cell
per panel, rather than corrupting the whole future stream. With nine panels,
its four-character language-score delta involves at most 36 windows (before
deduplication). Adjacent transpositions connect every initial permutation.

## The two endpoint directions are equivalent with an arbitrary initial key

If a move-back deck starts as the reversal of a move-front deck, the decks
remain reversals after every observed card. Their emitted ranks are complements:
k_back=82-k_front at every position. Therefore an unknown-initial-deck model
with arbitrary rank-to-letter map f has the same decipherment capacity in both
directions: reverse the initial ordering and use f_back(k)=f_front(82-k).
There is no reason to count them as independent unknown-key replications or
double the model search. Their FIXED numeric-initial-order screens remain
distinct because [0,...,82] is not its own reversal.

All three conditional identities above are checked on random synthetic decks
and streams by experiments/stream_codecs/test_initial_key.py. The test does
not load or fit the Noita ciphertext. It is a mechanics check, not planted
language/key recovery and not an independent prediction of the target.

## Prospective implication and boundaries

A joint search over an unknown initial ordering and an unknown rank-to-letter
map could use local exact score updates, with card swaps and letter-map moves.
This would be a NEW, larger-key model, not a successful reinterpretation of a
failed fixed-initialization screen. It adds log2(83!) bits of initial-key cost,
needs its own frozen search/selection budget and random-initial-deck planted
recovery gates, and must be evaluated on the same structure-preserving controls.

This derivation supplies neither a key nor an optimizer recovery guarantee.
If a bounded optimizer cannot recover planted arbitrary initial keys, a failed
Noita attempt is UNKNOWN, not a cipher-family exclusion. A language-like fit
would still need coherent meaning, frozen suffix generalization and a complete,
independently checked carrier mechanism before solving the actual puzzle.
