# N359: one shared XGAK update and a universal no-double guarantee

Source-grounded question: N358's original XGAK definition explicitly includes
the same permutation for every input with different output heads (progressive
example). Could an arbitrary shared permutation, including MULTIPLEcycles,
explain the Eyes while guaranteeing no repeated output for ALL input pairs?
N155only covered the single83-cycle/linear-step case using within-panel lags;
this checks a different, cross-panel invariant independent of cycle structure.

Model: common initial83-card deck C, one fixed P applied once per symbol in
EVERYpanel, stationary set H of all available output heads. Emit D[h] then
D<-D o P. Read-after is equivalent under fixed-head transport. P/C/H all
unknown, no alphabet cap, aliases allowed. Same clock phase across panels.
Test both allraw h0 and discard-raw0/commonbodyphase h1. No per-panel IV-dependent
state, variable updates/phases, clock or carrier rejection rule is included.

Necessary condition for universal prevention of doubles: H intersect P(H)
is empty. Thus V_t=C(P^t(H)) and V_(t+1) are disjoint at EVERYtime. Consequently
no observed symbol at column t in ANYpanel can equal a symbol at column t+1
in ANYotherpanel. A single cross-panel witness refutes ONLY this conjunction.
Observed absence of doubles alone does NOTestablish the universal guarantee.
Include an explicit valid shared-P counterexample where the particular messages
avoid doubles despite overlapping supports, to prevent that broader inference.

Actual budget: all cross-panel neighboring-column comparisons inside the frozen
prefix raw[h:floor(2*n/3)) for h0/1, using solefull1036corpus. Store every match
and one source witness, no adaptive full/suffix/phase/pair expansion. Matches
may overlap and are not independent. No actual key search, plaintext alignment,
language assumption, optimization, timeout, holdout or forecasting claim.

Before actual: all permutations and head subsets for n2..6 (50360cases), direct
all-head-pair output test vs set-disjointness. Six fresh full-nine-shape known
keys359001..006,37heads, arbitrary label order, three cycle types [83],
[2,4,7,29,41], [3,4x20], two each. Construct H as a cycle independent set;
include at least one head per cycle; no source-replacement or raw coverage/
no-double filtering. All shared-P outputs must pass cross-column constraint
for both framings. This is known-key mechanics, not unknown-key recovery.

One global full-corpus label permutation seed359201 transports every match/
witness exactly; invariance, not a null/controlrank/statistical replication.
Independent checker compares full adjacent column SETS vs producer pair loops,
validates every raw span/value and transport, recomputes tiny inverse-map tests,
and replays all6216fixture readouts with inverse positions. Source N358receipt
hash, corpus/key/code/plan hashes and zero-based/headerinclusive/halfopen raw
coordinates recorded. Append ledger and run verify.py. A failure does not
identify S83, require hidden-state GAK, or exclude shared-P models whose
no-double observation is accidental/carrier-controlled.
