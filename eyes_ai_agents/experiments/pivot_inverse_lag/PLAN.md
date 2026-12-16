# Opposite common-read-position orientation

Separate test from N637; do not extend its lag1 bound to this orientation.
Read the pair at1,j and update0<-j,1<-0,j<-1. Five auxiliary output labels
may have their own state, but auxiliary steps leave the13-card permutation
unchanged. Pair-label chart is arbitrary/shared and initial states may
differ. No numeric ordering, plaintext alphabet or common reset is used.

At successive pair steps let a_t be the card at position1 before output.
The old pivot becomes the next common-read card, while the selected card
becomes the next pivot. Hence the selected card at t equals a_(t+2), and
output e_t={a_t,a_(t+2)}. Therefore e_t and e_(t+2) share a card. They may
be identical; ignore self-loops. Every pair eye has at most22 distinct
neighbors in the pair-step lag2 graph.

Auxiliary labels must be removed to count pair steps correctly. To bound
their choices, use the four corrected trimmed word hypotheses from N635:
an auxiliary5-set is preserved by every observed relative map, so is a
union of observed map components. Grant arbitrary permutations within
that set; do not restrict to pointwise-fixed labels. These plaintext-word
hypotheses are additional assumptions relative to N637's unconditional
raw-degree proof. Evaluate all invariant5-sets and raw payload offsets0,1,2.

Falsifier: every auxiliary choice forces a pair eye to have at least23
distinct lag2 pair-step neighbors. Save a raw three-event witness per
neighbor and the rejected auxiliary set. A survivor is only a necessary
degree relaxation, not a pair embedding or full history. Budget100000
auxiliary subsets per dataset/framing, no optimization/native solver;
incomplete/capped sets UNKNOWN. No later cap/threshold changes.

Controls: four fresh target-length physical sources638000..3, random pair
charts and independent initial card permutations. Inputs over11 pair
heads plus5 auxiliary codes are copied at the four corrected word windows.
Even seeds have static auxiliaries; odd seeds use an independent cyclic5
readout state, testing nontrivial preserved auxiliary classes. No conditioning.
Same enumeration/cap across controls; true auxiliary set must survive all
three payload offsets. Exact source/input/key hashes recorded. Enumerate
all three-pair-input words for card counts3..13, including identical lag2
outputs; independently check the derivation and physical source traces.

All1036 corpus cells from data/corpus.json, exposed, coordinates raw zero-
based/header-inclusive/half-open; offsets explicitly named. No Caboose,
statistical significance, key fitting, language or predictive reserve.
N637's result and broader two-varying-read-position prototype remain
unchanged. An exclusion here requires the unchanged-vertex auxiliary rule.
