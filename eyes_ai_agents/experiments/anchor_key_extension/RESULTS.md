# Exact adjacent-anchor fit through 44 symbols per panel

Starting from N1192's exact 26-cell witness, direct search found one common
83-card deck and one fixed 37-slot read map that replay raw `[1:45)` in all
nine Eyes panels. This covers 396 cells, up from 234, with both adjacent
anchors used. The frozen 44-cell key becomes unreadable at raw indices
`45,45,46,46,46,46,45,46,45` in panel order.

The physical rule is to read a card, swap it with anchor 0 or 1 according
to its read slot, then rotate right one. Both post-swap landing slots are
unreadable, preventing doubles by construction. During search, allow a bit
for every slot, replay the observed card labels to infer which slots were
requested, and count reads in the two forbidden slots or outside the most
used 37 legal slots. Charge earlier fitted cells triple weight. Proposals
swap two starting cards or flip one anchor bit. A zero score requires both
anchors and a valid common read set, so every accepted key can be checked by
physical replay. No plaintext or chosen isomorph alignment constrains the fit.

| Search | Known-good control | Eyes |
|---|---|---|
| From 26 through 30, 36, 42 | All three depths fit | All three depths fit |
| Four-cell jump to 46 | Best weighted loss 3 | Unrun |
| One-cell advances from 42 | Fits 43 and 44, best loss 2 at 45 | Fits 43 and 44, depth 45 unrun |

The 42-cell control is the same physical plant that CP-SAT timed out on in
N1192. Its blind 26-cell seed was recovered in 5.62 seconds. The direct search
then reached depth 42 without knowing the planted root, using about 2.38
million proposals across the three stages. The longer gates used the same
control and matched proposal budgets. A failure at depth 45 leaves the
target unresolved there. The continued fits establish compatibility with
this model on the stated prefixes. The short frozen continuations supply
no language or plaintext identification.

The separate audit recomputed all 144 retained candidate scores using a
physical deck, checked control hashes and gate coverage, and independently
replayed every accepted key until its first unreadable cell. The sole
target corpus is `data/corpus.json`, all 1,036 cells loaded and previously
exposed. Coordinates are zero-based and header-inclusive. See the [audit
receipt](audit.json), [initial plan](PLAN.md), [coarse plan](LONG_PLAN.md), and
[one-cell plan](FINE_PLAN.md). The experiment used CP-SAT 9.15.6755 and Numba
0.68.1 with NumPy 2.5.5. Candidate roots and anchor bits are saved in the
hashed JSON receipts audited there.
