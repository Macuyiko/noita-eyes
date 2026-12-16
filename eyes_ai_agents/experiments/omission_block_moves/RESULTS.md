# Aligned-block omission recovery fails its fresh-key gate

**All four fresh-key plants fail the90percent reserved-text gate. No actual
puzzle or control fits were admitted.** The omission mechanism remains
UNRESOLVED; failure of this search is not a cipher/language exclusion.

| Scoring profile | Plant | Correct reserve characters /348 | Accuracy |
|---|---:|---:|---:|
| en37 | 0 | 34 | 9.77% |
| en37 | 1 | 20 | 5.75% |
| fi40 | 0 | 38 | 10.92% |
| fi40 | 1 | 73 | 20.98% |

The model is unchanged from N156: restore a fixed unknown83-card order at
each step, omit only the previous ciphertext card, and decode the selected
rank through an unknown shared character map. First cells are ordinary.
No plaintext alignment, crib, source passage identity or header role is
assumed for the actual puzzle. The37/40letter-digit-space models are explicit
scoring hypotheses, not established plaintext alphabet limits.

The materially different proposal exchanges two adjacent blocks of alphabet
cards AND their aligned rank-to-character entries. For every card, its upper
reading F[q(card)] is preserved. Its lower reading comes from its preceding
rank, so changes are confined to at most three join cards. Cross-block
previous/current comparisons can still change decoded text. The old10percent
coupled two-card proposal is replaced by this block proposal; the50percent
map,20percent adjacent-card,20percent arbitrary-card proposals and annealing
temperature schedule remain unchanged. No old result is rewritten.

Four fresh random order/map/carrier keys use preselected texts at offsets
16000/19000 of the last20percent of the already known N282English/Finnish
normalized sources. These are fresh encrypted keys/carriers, not blind
generalization to unknown literary sources. All nine raw shapes are retained
without coverage conditioning, replacement or resampling. Model training uses
the first70percent of those sources. Native fitting receives ciphertext,
quadgram/unigram/monogram score arrays and fit seeds, not true C/F or plaintext.
The supervisor holds the complete fixture truth and model source values;
there is no process-isolation/blind-human claim. The scoring function does
not access reserved source values to decode.

All4x16starts x1million proposals completed normally:64million fitting
proposals plus a separate512proposal mechanical trace. Each restart is selected
only by688prefix cells; its frozen key decodes all1036, with348reserve cells
scored without resetting previous output at the split. The600second check
between restarts was not reached. No extra seeds, changed temperatures,
model variants, nearby sources or puzzle fitting followed the gate failure.
This is not a paired causal performance comparison against old keys/profile
sets; it establishes only that this new method is inadequate at the frozen
budget. The planted cipher family is not excluded.

Independent check.py imports no omission engine. It literally removes the
previous card before indexing, reconstructs Counter quadgram/monogram scores
for every one of the64restart-best keys, checks highest-training selection,
all frozen full outputs/accuracies and supplied-key/source/input hashes. It
also checks all512trial and current-state keys, score deltas, temperature/
Metropolis decisions and best key. All58actual block proposals in that trace
have their cuts independently recovered and aligned C/Fpermutation/upperreading/
three-seam preservation verified. Not all64million native proposals are audited;
global optimality and unique original-key recovery are not claimed. Language
model table construction is shared and explicitly hash-bound.

Only small current generic scoring helpers are reused; no old workspace or
large historical solver framework is imported. Old N156/N242files remain
read-only. make_engine.py records the exact source derivative and engine.py
is hash-bound. The full sole1036target corpus is loaded/hashchecked, never
replaced by a plant. Actual data are previously exposed but unused for new
fitting. Coordinates raw0basedheaderinclusivehalfopen, train[0:floor2n/3),
reserve[cut:n). No statistical null or p-value is assigned to these plants.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
a875f9fa803752c4a5bc7c11564f3d64a436830eb99e59dcbc00adf6f18f244d.
Source/model/input/key/dependency hashes and all fitted profiles are in
result.json; trace.npz and checker/result hashes are bound by check_receipt.json.

No plaintext/key recovered. The block neighborhood does not earn an automatic
optimizer or budget extension. An independently informative key/construction
constraint or substantively different inference would be needed to revisit.
