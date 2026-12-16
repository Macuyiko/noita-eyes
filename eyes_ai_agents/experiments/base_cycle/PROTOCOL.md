# N40 — output-position cycle bound for base-plus-top-swap decks

## Model, new scope and exposure

Each output applies ONE shared arbitrary base permutation to an 83-card deck,
swaps positions 0 and h, then emits position 0. The globally active selector set
has at most 30 ranks, anywhere in 0..82. Every cell is ordinary, including first
symbols. Initial decks may be arbitrary and even differ between panels. No other
updates, duplicate visible labels, plaintext alignment, language or crib.

This is a hypothesis, not an authenticated construction. N09 excludes an affine
base/identity-initial-key/cap42 family; preserve that result. N40 does not rescue
it or fit a larger key. It derives a necessary constraint for ANY common base
under a different, explicitly frozen cap30. The read-only historical
SHARED_ORDER_SWAP_SEARCH.md concerns reserve rotations and assumed equal-selector
motifs, not this ciphertext-only gap bound. No old executable code is imported.

Let f be the forward position map of the base, and r the cycle length of 0 under
f. Immediately after a card is emitted it occupies 0. Until its next occurrence,
at gap d<=r, its position before that occurrence's swap MUST be f^d(0). Before
then it neither returns to 0 nor gets selected, so earlier top swaps cannot move
it. At d=r its required selector is 0. Thus distinct repeat gaps <=r force
distinct selectors, whatever all initial decks and other base cycles are.

For every r=1..83, compute B(r)=number of distinct nearest-repeat gaps <=r in
training. If B(r)>30, exclude ONLY bases with that output-cycle length under the
specified cap/model. A surviving bound is UNKNOWN, never a compatible key. The
full 83-cycle case includes a full-deck rotation in ANY unknown card ordering.
Do not conflate output-cycle length with group order or whole-base cycle type.

## Corpus, split, budget, falsifier and controls

Use all1,036 symbols solely from data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates zero-based/header-inclusive/half-open. Train on each first
floor(2*n/3) cells (688total), including reset cells. Freeze cap30 before target
computation. Report full-corpus bounds only as exposed-data diagnostics, not new
gates or blind forecasts. All target data have been seen; this theorem is new
analysis of exposed observations, not new independent target evidence.

One deterministic previous-occurrence scan plus83counts; no key optimization,
parameter sweep or timeout. Record every gap event and full bound vector. For
each excluded r retain the first31new distinct eligible gaps encountered in
training panel/position order, with both endpoints and full raw interval. Every
counterexample to the mechanical identity falsifies the implementation/theorem;
it is never a cipher exclusion.

32global target renamings with Random(2026102840+400+i), same complete pipeline,
must preserve all gaps/bounds/decisions. These preserve equality/copy/overlap
structure, are invariances rather than statistical nulls, and receive no fit.

## Preflight, frozen before evaluation

Seed2026102840. Producer and independent checker must agree BEFORE target work.

1. Degree4: all24forward bases, all24initial decks, all4^5selector sequences.
   For589,824base/key/input cases, simulate actual decks; find every immediately
   previous occurrence, verify each eligible selector equals f^d(0), and that
   distinct eligible gaps lower-bound actual selector support. Include all r,
   selector0, repeats and inactive-base-cycle cases; no arbitrary cycle completion.
2. Sixteen full1,036cell plants at canonical lengths. Random(base+100+i): random
   initial deck; i<8draw a uniform arbitrary f, i>=8draw an83cycle via [0]+sample
   other positions. Sample30selectors excluding f(0), then uniform selectors for
   every cell. Record true base/key/input/output hashes, r, raw coverage and
   bound. Decode every selector exactly with the supplied key; every true r
   must survive cap30. No coverage retry or unknown-key-recovery claim.
3. Eight necessary-bound boundary pairs, Random(base+200+i), degree83/full-cycle
   f(j)=j+1mod83/random initial deck. For k=30or31 construct one panel for each
   d=2..k+1, with selectors [1]+[0]*(d-1)+[d]. The only repeated card in each
   panel has gap d; require B(83)=k and opposite cap30 bound decisions. These
   are BOUND boundary fixtures, not cap30 compatibility witnesses: their complete
   selector sets include the first/output setup values as well. No truncation or
   substitution for the canonical analysis corpus; retain all fixture cells.

There is no language source, plaintext hypothesis or fitted key in this stage.
Recovery here is exact supplied-key mechanics/eligible-selector recovery, not
unknown historical key or character recovery. Any preflight failure stops before
target computation; no post-evaluation cap/base/timing adjustments.

## Independent audit and completion boundary

Producer uses card-list base application/swaps and a previous-index dictionary.
Checker imports no producer: use forward position tables to regenerate mechanics,
backward searches for preceding repeats, and separately compute orbit powers.
Verify all fixtures, bounds, exclusion scopes, raw interval certificates, all32
renamings and exact hashes. Record null target key; no compatibility claimed for
surviving cycle lengths. Historical notes are provenance only, not dependencies
of the certificate. Keep original N09/N39results unchanged.

Append the concise ledger record and run python -B verify.py. No completion of
this experiment establishes the overall goal: complete historical mechanism/key,
meaningful nine-panel plaintext and independently distinguishing replay remain
required. Use the bound to guide a surviving construction/recovery question,
not substitute a narrow exclusion for the full solution.
