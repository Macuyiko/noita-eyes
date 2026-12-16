# Affine common-base plus one top swap: exact small-key recovery test

N08 failed its arbitrary-initial-deck joint recovery gate; it is parked, with
no target fit. This is a DIFFERENT, smaller physical-key model, not a larger
budget or a success reinterpretation. A public practice account supplies the
base-then-top-swap architecture, but not a Noita key or author clue:
https://raw.githubusercontent.com/mvelzel/eye-vibe/main/practice-puzzles/04-known-plaintext-s83-deck-swap.md
The historic SHARED_ORDER_SWAP_SEARCH.md was inspected: its reserve-slot
rotation and hypothesized motif equalities are different assumptions and its
conclusions are not inherited here. No old workspace code is imported.

## Exact model and falsifier

For each panel, reset an 83-label deck to identity. One unknown shared base is
pi[i]=(a*i+b) mod 83, with a=1..82, b=0..82 (6,806 keys). Each input selector h:

1. applies the common base: shuffled[i]=deck[pi[i]];
2. swaps shuffled[0] and shuffled[h];
3. emits the new top card.

For a fixed base, inverse decoding is unique: apply the base, find the observed
card's current rank h, emit h, and swap it to the top. Thus the whole selector
stream is determined without guessing plaintext or fitting operation tables.
All input symbols, including panel-initial symbols, must use at most 42 distinct
selectors globally. This cap is a bounded hypothesis, not a proven plaintext
alphabet. Header roles, language, plaintext equalities and letter identities
are not assumed. Unknown arbitrary starting decks, non-affine bases, and two/
three-swap operations are outside scope, NOT excluded by this test.

The emitted previous card is at pi^-1(0) immediately after the next base step.
Avoiding that selector forbids adjacent ciphertext doubles. The model has a
noncommuting state architecture and a genuinely small common-base key; it is
not the common-affine RELABELING model N04 excluded.

Falsifier: every base requires >42 selector values on training. Since selector
support can only grow, that exactly excludes the stated family on the full
corpus. A surviving base is compatibility, not historical authorship or meaning.

## Corpus, split, budget and selection

Load/validate all 1,036 symbols solely from data/corpus.json. Coordinates are
zero-based, header-inclusive, half-open. Train on first floor(2*length/3) cells
per panel, retaining resets and a shared global selector support. The remaining
suffixes are retrospective evaluation. Every target cell has been inspected
before; no blind historical holdout exists.

Exhaust ALL 6,806 bases, rejecting a key at its first 43rd distinct selector.
Save ordered rejection-transcript hashes and coordinate counts. Keep all
training survivors. Freeze the survivor minimizing (selector_count,a,b), without
looking at suffixes or language. Never select a base by best suffix text. For
the frozen base report all suffix selectors, new selectors and total support.
Key cost is log2(6806) bits plus full model/cap/selection description. An eventual
selector-to-character map and any extra carrier choices have additional costs.

## Recovery and arithmetic gates

First compare the modular-position decoder/selector-support enumeration with
an independent actual-deck implementation on 32 tiny p=5 instances, enumerating
all 20 affine bases and using a two-selector cap.

Generate eight p=83 full-length plants, two for each of N06's frozen language
modes. Fresh texts use offsets 20,000 and 23,500 in the resource's reserved
final 20%. Assign each occurring character ONE distinct selector. Sample random
affine bases and selector maps; exclude pi^-1(0) from selectors. To permit all
83 cards, cover every base cycle not containing position 0 with a selector;
reject a key draw if more cycles than available character selectors make this
impossible. Condition only on observing all 83 ciphertext labels and no doubles,
not on optimizer output. Retry key draws at most 100 times. Record the selection
and exact generated key hashes; sources are calibration, not Noita cribs.

On each plant, the training-only base selection must recover its exact (a,b).
Freeze that base, then forecast every suffix ciphertext using ONLY its raw
prefix and the TRUE synthetic selector-input suffix, which is supplied after
key freeze. Require all 348/348 cards predicted. This is explicitly known-input
synthetic prediction, NOT a claim that Noita plaintext is known. All eight
mechanical recoveries must pass before target structural fitting is allowed.

For optional letter recovery, run the unchanged N06 eight-restart/two-million-
proposal fitter on the selected selector stream, independently for each mode.
Both plants of a mode must recover >=90% training/suffix characters and beat
constants before that mode can fit a real surviving base. Language gate failure
does not exclude a cipher or language and does not invalidate an independently
verified exact structural exclusion from the exhaustive mechanical search.

## Controls, audit, and stop

After mechanical admission, apply the identical 6,806-key search and base
selection to the real corpus and eight GLOBAL random label-permutation controls.
These preserve ALL raw ciphertext equality/copy patterns and dependencies up
to uniform renaming. They disrupt numeric base structure, the restricted key
family being tested. Control counts are descriptive, not a discovery p-value.
For every surviving selected base, admitted language modes get the same N06
fit budget; no other base may be substituted after evaluating language.

Base seed 2026102708; tiny examples add 1; plant seed adds 10,000*mode_index+
100+i. Controls use base+400+i; language fitting uses the plant seed for plants,
base+10,000*mode_index+300 for real and +500+i for controls. Freeze all modes,
caps, seeds, budgets and reset/timing rules before execution. No alphabet cap,
initial deck or swap-count expansion after evaluation.

Independent verification must use actual card lists and forward permutations,
not the modular inverse-position engine. Reconstruct each failure/survivor,
plant, frozen prediction and any letter fit; use N06's independent scalar scorer
for language. Record exact source/corpus/code/key hashes and all scope limits
in results and ledger.csv. Stop after this fixed test and audit, and run the
core verifier before baseline claims. No replay, support count or fitted text
alone completes the overall Noita solve goal.
