# N357: independent-head output-only edit relaxation

Reason: N353explicitly excludes independent output heads. The user-supplied
XGAK discussion distinguishes equal state updates from equal readouts. This
experiment checks that missing semantic scope on the SAME E1/W1 pair, not a
wider pair/shift sweep, larger budget, new head-slot fit or repair of N353.

Model: each plaintext character (or fixed encoder input code) chooses a fixed
position permutation P and fixed output head h. Read D[h] then update D<-D o P;
read-after-update is absorbed by replacing h with P(h). Different characters
may share P but choose different heads. Initial decks arbitrary. No learned
key, alphabet cap, language, plaintext-identity premise, or category count is
imposed on target. Random/state-dependent head choices for the same character
are outside a plaintext-distance reading; then only chosen-code edits count.

Identical consecutive input codes keep the relative card bijection fixed and
give isomorphic OUTPUT runs. The preceding output may have used different
heads; it is NOT constrained as the entering state. N353's extra entry-cell
constraint cannot be borrowed. Every edit may reset the relative map freely,
a necessary relaxation not proof of a shared83-card key.

Question/falsifier: can four insertions alone explain E1/W1 under this broader
model? Compute exact minimum unit insertion/deletion/substitution count in the
output-only relaxation. Do not identify edit locations or infer a real key
from a minimum path. Compare both raw[0:n) and explicit raw[1:n) framings.
Whole1036solecorpus retained; ONLYE1/W1 supply target constraints. All preexposed,
descriptive conditional bound, no fit/holdout/forecast. Canonical raw0based,
headerinclusive,halfopen; path coordinates relative to declared raw start.

Graph: node(i,j) is consumed output counts after an edit. Match any k outputs
0<=k<=max_isomorphic_prefix(i,j), then edit one/both next inputs, cost1 and map
reset. Equal-length terminal isomorphic suffix costs0. Include empty boundaries.
Save all maximal runs, reverse distances and an attaining path; independent
potential inequalities certify no cheaper path.

Before target: all961pairs of binary traces lengths0..4 compared to an exact
stepwise partial-map alignment oracle. Six fresh full-nine-shape83-card/37-input
fixtures, seeds357001..006; distinct random heads and two shared position updates
(83cycle and adjacent swap), random input-to-category map, random initial decks.
W1 input word is E1's word with four insertions AFTERthefirstinput. Generate full
raw lengths (99/103/etc), then both first-cell framings must retain optimum4.
No no-double/coverage/language conditioning or input replacement. These are
structural alignment mechanics, not unknown-key or plaintext recovery.

One pinned N242control gets the same pair/framings/full finite alignment budget;
it preserves raw counts/bigrams/repeated4grammultiplicities, not the whole cross-
panel alignment structure. Not a statisticalnull/p-value/independentreplication.
No optimizer/timeout or adaptively added pairs. Independent checker rebuilds
run lengths by previous-occurrence distances, checks every graph edge potential,
paths, physical inverse-position fixture replay and all hashes. Run verify.py,
then append scoped ledger. No follow-on key/source/headvariant search is licensed
by a small bound or the difference from one control.
