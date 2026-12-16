# The three alignments cannot be identical ordinary-deck move words

Each of the three N35 alignment hypotheses fails a necessary condition of the
ordinary model: apply fixed selector position permutations, then emit the top
card. No key search, selector-count cap, shared-reset assumption, affine state
ordering, or group classification is needed for this contradiction.

The label bijection relating two decks under identical position moves also
relates their entry heads. Since the previous emitted card remains on top,
the correspondence must extend left by one ciphertext cell. THEOREM.md gives
the direct cancellation proof; it works for arbitrary distinct starting decks.

| Assumed equal move words | Conflicting preceding/interior pairs |
|---|---|
| E2[39:71] / E2[74:106] | E2[38]=3 -> E2[73]=77, but E2[65]=61 -> E2[100]=77 |
| E4[57:90] / E5[58:91] | E4[56]=79 -> E5[57]=19, but E4[68]=79 -> E5[69]=9 |
| E4[68:102] / W4[71:105] | E4[67]=26 -> W4[70]=26, but E4[90]=26 -> W4[93]=21 |

The first requires two different labels to map to77; the others require the
same label to have two different images. All are incompatible with a bijection.
The windows themselves remain valid ciphertext isomorphisms.
An L-cell isomorph may still represent an entry head followed by L-1 common
moves. The entry test alone therefore does not force a state-dependent cipher.
That phase interpretation is separately tested for one specific construction
in ../trimmed_move_clock/RESULTS.md; it is not an N236 success or a general
ordinary-deck exclusion.

## Consequence for earlier work

N35's implication that an ordinary83-card/shared-reset model with ALL THREE
identical-selector-word assumptions would generate A83 or S83 remains a formal
conditional implication. Its premises are now shown inconsistent with this
ciphertext under the exact ordinary emission semantics. It does not identify
two still-viable mechanism candidates. N35's source/group proof is not rewritten;
this is a simpler new necessary-condition audit of its Noita premises.

This does NOT invalidate B03's all1036-cell compatibility witness: that witness
never supplied these equal move words or established plaintext. It does not
exclude arbitrary deck ciphers. Equal plaintext may choose different moves in
homophonic or state-dependent schemes, and emit-before-move or a different
observation convention requires a different alignment argument. It does remove
the basis for treating these exact windows as equal fixed-selector words in
the ordinary model. N234's descriptive pattern signal remains unchanged.

## Verification

All1296 degree3 pairs-of-decks/two-permutation-word combinations and32 supplied
degree83/40-operation cases obey the entry-head condition. A deliberately
isomorphic word pair with conflicting entry heads fails. The independent
checker uses inverse card-position updates instead of deck-list rearrangement,
and pairwise equality comparisons instead of the producer's partial-map code.
It verifies every tiny case/digest, every large supplied example, all source
coordinates and contradiction pairs, relabeling invariance and current hashes.
This is mechanical/theorem verification, not a null significance calculation.

Full1036 data/corpus.json unchanged, all data and windows previously exposed.
Positions zero-based/header-inclusive/half-open. This is retrospective exact
premise checking, not a new blind plaintext forecast. No historical key,
language, plaintext, or solution was recovered. No shelved SAT run was resumed.

Run uv.exe run --no-project python -B experiments/entry_head/run.py and check.py.
