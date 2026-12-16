# Joint trigger trees for all nine panels

Use the same widths 27 and 37, all 42 structurally no-double ordinary
strides, one common starting deck at raw 1 and head zero as trigger. Let
each trigger replace the deck by a fresh permutation, requiring the
updated trigger card to land at one common slot d outside the read window.
Within a cohort, panels see the same arrangement as long as their trigger
histories agree. When one label triggers, all panels reading it enter a
new frame. The other panels retain their old frame and all of its prior
observational constraints. All-different is exact in every frame. The
model is a relaxation of a single fixed trigger permutation.

Use the one-step echo rule to force trigger labels. If a panel's next
label is read by any member now, an ordinary update cannot reach it.
Different forced labels invalidate the cohort. Recursively test all
remaining schedules and propagate possible d as a slot bitmask. Cache
fresh-frame subproblems. Compare pure pairwise N1161 landing compatibility
against joint completion of the entire corpus. Before selecting a witness,
use only full ciphertext, no plaintext, English prior or alignment ties.

Run each stride with a 25-second or 100,000-node cap, allowing up to six
independent processes. Retain disjoint masks of witnessed and undecided
landings. Closed cases support exclusions, while capped cases require
specific unknown masks. Save a full relaxed witness for one admitted
landing per stride and replay that witness independently. Two physical
positive controls use full-size shared-root decks and fixed trigger maps.
Tiny controls exhaust all relaxed schedules and match outcomes including
negative perturbations. The previous N1161 pairwise comparison remains
retrospective because all Eye inputs were exposed. No key recovery or
future ciphertext prediction is attempted in this relaxation.
