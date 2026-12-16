# N733: complete physical replay of the frozen surviving chart

Frozen2026-11-13 before examining its physical commands. The ONLY actual chart
is N730actual_case007_t32_ctx1, verified geometry for retained words0/2/3;
do not fit a different chart or silently adopt deleting word1 as historical fact.
All1036 solecorpus, raw0based/header-inclusive/half-open, same four word windows.

Exactly test all4320 common initial head orders preserving the initial blank012.
Tile positions follow literal raw swaps on the fixed84triple board. Inputs are
position triples stably extracted tofront. The N71880command recipe excludes
012,013,034,345. Intersect legal-input frame masks over every cell/panel and
equal-input masks over words0/2/3. Nonempty intersection requires full forward/
decode/inverse replay before compatibility. Empty rejects this chart only.

Separate diagnostic relaxation permits all83nonblank triples; it does not turn
an80command failure into a key. Check every word's input equality in that
relaxation, including droppedword1 descriptively. Compute convergence and
post-convergence mismatches to identify missing entry-head conditions.

Exact acceleration: propagate head-order->4320-bit-frame-mask groups and merge
identical heads under known target triples. Save input-command/frame partitions
at all word cells and legality masks. Do not discard illegal80frames during
head propagation; they remain useful for the83move diagnostic but are excluded
from final80validity. No beam, truncation, candidate selection or native solver.

History theorem: after stable partitions by target triples, order is descending
lexicographic membership history, ties retaining initial order. Distinct histories
for all9cards imply permanently forgotten initial order. Validate all head
permutations/target sequences of length<=3 for n4/5. Independently audit real
frame partitions by sorting histories instead of merging transition states.

Controls: same full4320-frame protocol on both exposed full N718 physical true
charts, properly conjugated using the saved N727rename. Both true head frames
must survive all retained words/legal80moves and recover all1036known commands.
Also full literal forward/decode/inverse checks for candidate and controls in
the83move relaxation; supplied controls are not unknown-key recovery.

Budget: complete deterministic analysis or60s/dataset; capUNKNOWN, no exclusion.
All data/chart exposed, no prediction/LM/alphabet fitting. Record corpus/key/
code/coordinate hashes, mask proofs, independent audit/ledger/baselineverify.
No proof here can reject the surviving-policy family or recover historical PT.
