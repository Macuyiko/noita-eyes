# All nine full panels and 93 selected input equalities on one frozen chart

all_93.json has one 83-card, 41-move three-slot tree, nine independent
entry permutations, and 1,036 input codes. It uses 37 distinct codes.
The E2 chart, word and starting deck are exactly the previous recovered
fit. E1, W1, W2, E3 and W3 are carried over from N1002. E4, E5 and W4
were solved jointly with their whole panels in scope. Independent
literal forward and reverse decoding checks all 1,036 cells and recovers
all nine starting decks. The same E4 word satisfies both cross-panel
hypotheses including their overlap.

| Tied input intervals | Matches |
| --- | --- |
| E2 [41:71) and E2 [76:106) | 30 of 30 |
| E4 [59:90) and E5 [60:91) | 31 of 31 |
| E4 [70:102) and W4 [73:105) | 32 of 32 |

All positions are zero-based and header-inclusive. These are the
three specified hypotheses, not every historical proposed alignment.
The conclusion assumes an independently fitted deck at raw 0 for each
panel. There is no common reset or language mapping in this witness.

## How much ambiguity survives

Even holding fixed all four words involved in the ties and every
panel's set of used codes, at least **6,370,099,200** globally
inequivalent input equality patterns produce the same ciphertext
on the same chart with all 93 ties. This count excludes uniform
renamings of the whole alphabet. It also leaves each panel's internal
equality pattern intact. It measures cross-panel ambiguity and supplies
no count of plausible natural-language messages.

Two groups of leaf moves have interchangeable head/tail pairs, one of
size 2 attached to slot 7, the other of size 7 attached to the spare.
Permute such pairs and their initial cards together on a panel. The
chart and every emitted card stay the same. Keep E2/E4/E5/W4 fixed.
On each other panel record which positions use which code from those
fixed panels, omitting the names of all other codes. A difference in
any recorded position changes a cross-panel input equality and survives
any global renaming. Restricting to permutations preserving each panel's
used-code set gives 48, 48, 240, 48, 240 distinct signatures respectively
on W2, E1, E3, W1, W3. Independent choices multiply. Without preserving
the used-code sets this same construction exhibits at least
120,445,039,411,200,000 globally inequivalent patterns. ambiguity.py
checks chart invariance and replays a representative for every signature.
Separately, the fixed exact words and chart leave approximately
2.03e173 completions of the nine initial decks from never-read card
labels alone. These completions do not change any words.

## Search and controls

Unify the owning component of labels at tied positions, then search
both directions from aligned centers on all frames together. Tied
positions refer to the same input variable. Independent entry card
bindings are maintained per panel; local chart components are common.
Disjoint local solutions are assembled and physically replayed. The
first eight 60,000-proposal searches per condition recovered full-length
plants, both actual cross-panel intervals on crops, and the complete
E4/W4 pair. Larger runs fit both intervals with 26 cells of context.
Growing the evaluation region inside a run, while allowing earlier
input assignments to change, gave eight full H2 pairs and one full
joint H2/H3 triple in 36 trials per condition, 800,000 proposals each.
No failed finite search is an exclusion.

Four matched sets shuffle only the surroundings of the three tied regions
on E4, E5 and W4. The anchor ciphertexts, panel histograms, lengths and
lag 1 through 4 equal-label counts are preserved exactly. E2 and the
other five panels remain fixed. The same 36 seeds, frozen chart, packings
and proposal budgets found 1 complete joint fit on the exposed target
and 0 on each matched set. This is a solver recovery comparison; the
target helped develop the search, and failure on a control does not
prove it unsatisfiable. No ciphertext holdout or historical decipherment
is claimed. audit.json pins the input, precursor all-panel witness,
joint solver and resulting full replay.
