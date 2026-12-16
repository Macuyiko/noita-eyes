# Five-output auxiliary wheel for the pair prototype

Construction hypothesis: thirteen-card pair branch as in N635 with two
varying read positions and a pivot three-cycle. Replace static auxiliaries
with independent phase z mod5. Each auxiliary input selects one of at most
two distinct nonzero steps S; advance z then emit wheel_label[z]. Pair
steps leave z unchanged; auxiliary steps leave the cards unchanged. Known-
state inputs decode uniquely and their updates invert. Both branches
guarantee no adjacent identical output for any input word. Repeated words
give card-induced pair renamings and a constant auxiliary wheel shift.
A37-input example has35 pair heads plus2 auxiliary steps; this is not an
established plaintext alphabet or recovered mechanism.

Test only the necessary auxiliary trace, not the unknown pair chart. Use
four corrected trimmed word hypotheses and all1573 invariant auxiliary
five-sets. Enumerate all24 charts with smallest eye fixed to phase0 and
all10 nonempty step subsets of {1,2,3,4} of size<=2. Every consecutive
auxiliary output within each payload must differ by an allowed step.
Each observed input-word map restricted to auxiliaries must be a constant
phase shift. Missing relative-map entries impose no constraints.

Falsifier: no chart/step choice survives for any auxiliary set. Survivors
are necessary auxiliary witnesses, not pair geometry, full histories or
plaintext. Budget all1573*24*10 cases per framing h0/1/2, no solver, no
later expansion of the step alphabet or phase-update rule. Pair-only
steps advancing the auxiliary phase are explicitly outside scope.

Controls: four fresh physical sources640000..3, target lengths, random
pair/wheel chart, independent panel card starts and wheel phases, random
two-step choices. Inputs uniform over35 lexicographic pair heads+2 wheel
steps and copied at the four corrected windows, unconditioned. Same full
auxiliary enumeration and chart/step budget. Generating auxiliary class,
normalized wheel chart and step set must survive for all three framings.
Exact source/input/key hashes; no language fitting or predictive reserve.

Independent audit: regenerate physical controls by identity-to-position
updates, enumerate auxiliary classes independently, and test all survivor
and rejection statuses through directed transition graphs and the24
five-cycle successor permutations. Exhaustive small wheel words verify
decoding, inverse state updates, isomorphism and no-doubles. No previous
target or control is treated as unseen. All1036 raw corpus symbols remain;
positions zero-based/header-inclusive/half-open, named payload offsets.

Prior N119/N618 pool tests do not test this exact preserved auxiliary
class with an unknown cyclic chart and two step sizes. N635 static-aux
limitation motivates this registered construction test; do not revise it
after evaluation. N637/N638 transition-specific exclusions are unchanged.
