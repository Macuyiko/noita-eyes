# N827: two-card projected prefix-tree initial-position relations

Frozen before source generation or target evaluation. N500/N504/N505 already
track independent card paths/capacity. This test couples TWO named cards under
the SAME physical swap at each observed output and shares their state at actual
ciphertext-prefix nodes. It is a necessary projection, not a full key model.

Model: exact Naugam p83,D33,S8,K41, emit deck[i], swap i/i+D, rotate rightS,
i=0..40, common arbitrary reset. Updates reversible. No PT word equalities,
language, numeric key order or universal family claim. Raw0 encrypted/external
both evaluated separately, all1036 or1027 cells; no joins between messages.
This fixes one proposed parameter choice, not all offsets/alphabet sizes.

For tracked labels A,B, state is their distinct positions(a,b). Known A/B edges
force the read head to a/b, require it<K, and apply the exact selected swap and
rotation to both cards. A different output is a wildcard: its head is neither
a nor b. It either touches neither tracked card (both rotate), touches A as
partner, or touches B as partner. Thus there are at most3 projected successors.
At every trie node outgoing different ciphertext labels must choose DISTINCT
read heads. The untouched category has capacity equal to the number of window
heads outside{a,b,a-D,b-D}; each available touched category has capacity1.
Enforce exact category-capacity Hall conditions. Known A/B child heads are
already removed from wildcard choices. Descendant viability is computed
bottom-up, ANDing all outgoing requirements, with exact selector matching.

Untracked card identities are forgotten beyond local sibling distinctions.
Wildcard choices can therefore disagree between different tracked-pair problems
or on untracked identity across times. A nonempty relation is NOT a physical
deck witness. An empty root relation rules out the exact stated common-reset
model if independently verified. Full-state projections need not be bijective.

Main computation: ALL3403 unordered label pairs0..82, ALL6806 distinct initial
position pairs each. Store exact packed root relations; compute all83 analogous
single-card projected domains as a baseline. Compare against the product of
single-card domains minus diagonal; do not call domain mass key entropy. No
pair/window selection, score tuning, statistical p-values or overlapping cases
as replications. Initial domain/arc-consistency/allDifferent filtering may be
reported as a necessary root constraint only, never as key recovery. No SAT
fit or plaintext forecast in this experiment.

Controls first: exposed full physical source673000 (1027 cells), and one fresh
source827000 generated once from the actual full raw prefix topology with a
random common deck and random distinct sibling heads in0..40, no word ties or
resampling. Reproduce full source encryption, all source true single positions
and all3403 true position pairs must survive. Prefix topology matched, recurrence
patterns not matched; controls validate physics, not a statistical null. Same
all-pair calculation/selection budget on controls and targets. If a control
fails or does not finish, targets UNRUN. No unknown-key calibration claimed.

Before full runs: generic p5/7 projected-tree results versus independent literal
read-head enumeration/injective sibling choices on200fixed tiny trees, all
initial tracked states. All physical full-deck keys for50five-card and10seven-card
tiny trees must survive when they replay the messages. Explicit adjacent-double
negative under universal no-doubles and a two-wildcard-child/same-unique-head
capacity negative. Generic Hall logic handles small K; main K41 untouched
capacity>=37 exceeds maximum9 siblings, permitting an exact fast special case.

Budget:8native threads,120-second shared wall deadline PER full dataset, checked
between pairs and every32trie nodes. Finite DP, no heuristic search. Timed-out
partial tables are not complete relations/exclusions; no unchanged longer retry.
Initial pair relations with zero support are independent rechecked before any
exclusion claim. Independent NumPy implementation recomputes8preselected pairs
per dataset (first,last, and6seed827999 draws) plus first empty relation if any;
all single-card domains and source true root states checked. This is sampled
full-size algorithm validation, not independent recomputation of every relation.
Any claimed multi-relation contradiction needs independent verification of all
relations used; do not infer it from unchecked native tables alone.

Sole actual analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw zero-based/header-inclusive/half-open, payload indices raw-external. Source
and all actual data previously exposed, fresh source seed frozen here. Record
input/key/code/relations hashes, exact counts, native terminal status, then ledger
and baseline verification. No solved cipher/key/language claim from projection.
