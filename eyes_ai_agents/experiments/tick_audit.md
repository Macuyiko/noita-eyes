# N2200 and N2201 — Recurring swaps under one possible double

Source data/corpus.json full, all nine rows. Zero-based header-inclusive coordinates. Two separate trials begin at raw 0 (1036 symbols) and raw 1 (1027). Every cell previously exposed. No predictive split.

All panels reset to the same arbitrary permutation. An input reads its own fixed slot h in an arbitrary readable subset H and applies one of two fixed slot permutations determined by h. At most one ordered input pair can produce a ciphertext double. Specifically, at most one readable h can send its card to another readable position, including itself. The solver allows any alphabet size. Events may recur without any limit.

## N2200. No plaintext assumptions

The default move rotates left one. At slot 0 alone, swap slots 0 and d first. Without loss of generality the unique trigger is named 0 by shifting the origin, but the partner distance is directed. All d=1..82 in both frames are UNSAT. This is the emitted-card trigger case. It does not cover a partner that varies with the input.

tick_swap uses the N1939 physical card CNF, with slot 0 readable, its tag set, all other tags clear. Each card is assigned exactly once in the initial deck. A conditional swap produces two new card tokens selected by the event bit. Each emitted label requires the slot containing it to be readable and its tag to equal that bit. A single shared allowance over the 83 source slots relaxes the no-double condition. All 20 generated keys with matching opening structure passed pinned checks and physical replay. Budget 50000 conflicts per case.

## N2201. With only 60 repeat-supported input matches

Use fresh_clock.ties with the repeat flag true. Keep all 60, including W1[42] ~ W1[72]. These are hypotheses. No intervening positions or language guessed.

Now any fixed set of readable heads can trigger the swap. More generally let the two moves be ANY permutations differing by a transposition. Name one move A and write the other as A after swapping two inputs. The following reduction covers the family.

1. An A-cycle containing neither endpoint is unchanged by both moves. Each of its cards advances one step at each tick. Its times of appearance require corresponding positions to be readable, independently of other cycles. Recomputing N1937 by matching and branching on forbidden adjacencies for all 166 size/frame pairs leaves only sizes 1 and 3. Both require the sole possible double pair. A singleton must be readable because every label appears. Each of the 12 possible oriented triples in either frame needs two readable slots, contains 17 and excludes 48. W1[42] reads 48 while W1[72] reads 17, so the proposed equal inputs exclude those triples. Thus at most one untouched fixed point remains.
2. On the active positions A either has one cycle or has two cycles joined by the transposition in the other move. In either case choose a full active cycle as ordinary, complementing the tags if required. Number positions along it so that it rotates left one. Either endpoint can be named 0. Active sizes 83 and 82 both give 41 unordered distances. When size 82, the fixed point may trigger either move but consumes the only possible double.
3. All 41 distances in both frames fail for both sizes. Together with the reduction this excludes every such pair of moves under the stated assumptions. Constant moves cannot fit either, since then every cycle would be untouched.

tick_link pilot on five distances x two frames had 7 UNSAT and 3 UNKNOWN at 65000 conflicts. tick_tree adds redundant equality of tags at tied reads and N1936 conditional common-opening clauses. If header tags match the two states coincide. If they differ, the two states differ only by exchanging the names of two initial cards until one of those labels is read. The stronger run and sweep at 115000 conflicts solved 81 of 82 full-cycle cases. The raw0 distance 8 retry solved at 130580 conflicts with a 400000 cap. tick_island uses a prefix tree and explicit 82-cycle plus stationary slot, 82 UNSAT at 115000. No timeout counted as an exclusion. The header strengthening and the budget both changed, so no speedup is inferred.

## Reproduction and limits

Use uv run --no-project --with python-sat python -B experiments/NAME.py and arguments as follows, in order.

    tick_swap
    tick_link
    tick_tree
    tick_tree sweep
    tick_retry 8 0
    tick_island
    tick_audit
    tick_audit verify

JSON beside scripts records hashes, solver outcomes and controls. tick_audit verifies input hashes and complete coverage and independently rechecks the cycle reduction. There were 60 pinned positive runs across both experiments including repeated pilot keys, plus 10 additional generated cases with different header tags and identical raw [1,25) ciphertext. These check encoding compatibility, not blind key recovery. Results rely on CaDiCaL UNSAT outcomes without separate proof certificates. Private initial decks, further possible double pairs, input-dependent swap partners, three or more genuinely distinct updates, and broader two-rule models remain open. N2201 also depends on the 60 matches. No decryption claim.
