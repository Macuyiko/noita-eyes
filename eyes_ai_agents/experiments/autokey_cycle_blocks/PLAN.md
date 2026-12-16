# Dominant-transition cycle initialization and order-block recovery

New METHOD, unchanged unresolved feedback family N36/N327:
q(c_t)=q(c_(t-1))+s(plaintext_t)mod83, arbitrary shared q83permutation,
37distinct nonzero English letter/digit/space increments, visible IV raw0.
No plaintext isomorph identities. No claim this is the Eyes cipher.

New pipeline guesses a dominant-input cycle from weighted observed transitions:
maximum-weight derangement assignment, then greedily merge its distinct cycles
by swapping two successor arcs with least weight loss (label-tie deterministic).
Follow the resulting83cycle from raw label0 to get a circular alphabet order.
The assignment is optimal as a matching, NOTan optimal Hamiltonian-cycle claim.
Dominant character need not be named space. Sorting/completion chosen before
source generation/fits; no key/source filtering.

Refine that one order in8restarts with whole-order moves:60% adjacent block
rotation using three cuts,20% interval reversal,20% two-position swap. Position0
holds label0; others free. Objective unchanged sum_d count(d)*log count(d),
temperature10to.05,250000proposals/start. Full weighted-edge objective rescore
each proposal. Keep best prefix score only. One initialization repeated8times
with different schedules, not8independent initializations. Affine q-gauge0/1
normalization is only for comparison, not used to restrict block moves.

Comparator:8fresh random gauge-fixed starts, unchanged N36 single-swap kernel,
250000proposals each, same objective/temperature/proposal budget. This compares
complete pipelines, not separate causal effects of initialization/neighborhood.
Both original and globally renamed view receive both pipelines =>8million
proposals maximum.600s between-start guard per arm. No extra starts, top-k,
assignment perturbations, stronger objective or budget after evaluation.

Fresh source: English37 current pinned N282/N36-compatible normalization, first
70% source LM unused; source last20%, centered1027-cell reserve passage, nine
body lengths. q and s random seed339001, no coverage conditioning/resampling.
Independent visible IVs. One global label permutation seed339002 gives second
view, NOTa second independent key/text. Both arm outputs on both views frozen
BEFORE examining true-q matches. Exact affine-normalized83/83q in BOTH new-arm
views required for recovery gate. Any failure stops; NOactual/control/character
map fit. This stage's success would still not identify plaintext or a cipher.

Before fits:20tiny n5 weighted matrices compare assignment optimum to all
derangements; patch one-cycle validity. Ideal dominant-transition weights at
n5,7,83recover canonical true order.64short n7 block-kernel runs independently
replay every proposal/acceptance/best key via Python scoring. No target data fit.
Random arm is comparison, label rename is invariance/robustness, not a null.

All1036sole corpus cells loaded/hash-checked for shape, unchanged. Prefix679
transitions uses current raw[1:floor(2*n/3)], reserve348 carries previous state.
All actual data previously exposed; retrospective, no held-out target discovery.
Raw0based/header-inclusive/half-open; circular order positions separately named.
Independent Counter score/source/physical inverse wheel/truth-key/hash audit,
assignment tiny oracle, all patch choices, every short kernel move, all32saved
restart best/final keys+scores/selection/schedules. Original N36kernel shared
hash-pinned; full8million trajectories not independently replayed. UNKNOWN or
failure is method limitation, NEVER exclusion of cipher/language.
