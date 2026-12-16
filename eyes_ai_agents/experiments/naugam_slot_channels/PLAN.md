# Complete parent/child emitted-card channels in the direct slot circuit

New inference over frozen N855, not a longer retry. Preserve every variable,
root bit, XOR/mux gate, selector, state and base clause. Add no variables.
For known output c: in parent, ID_i=c iff H_i inside read window, and
forbid c outside it. Original H_i=>ID_i=c already exists. In child, ID at
(i+D+S)%p equals c iff H_i; forbid c outside those translated positions.
The child channel includes forward bit implications. Each physical state
is a permutation and emitted c moves +D+S, so root-key feasibility is
unchanged. No plaintext equality, language, root order, resync or new key.

Extra per-edge clauses: p parent reverse/outside, K*w child forward and
p child reverse/outside;128 at p29/K14/w5 and453 at p83/K41/w7. Wrong
parent/child or shift convention must fail physical tiny validation, not
be counted as a cipher result. Record added-clause indices and compare
every other clause/variable/gate/state to N855 exactly.

Reuse identical N855 p5/p7 fixtures/seeds: all5280 physical root checks,
24 gate truth checks/62 exactly-one masks, full known and SAT assignments
against every clause and all stored decks. Native Painless3tiny preflights
SAT/UNSAT/SAT. Stop before large fit on any mismatch. Scope unchanged;
source truth valuations are separate, never sent to solver.

Then same immutable exposed848000/848001 controls, p29/D12/rightS2/K14,
261 training/87 reserve each; first SAT key frozen before exact-root/head/
87 reserve comparison. Both must pass before a separately frozen83-card
gate; stop on first failure. No actual or83-card fit in this plan.

Same pinned N825 image/binary as N855,16Kissat4.0.2/default diversification/
HordeSat, Docker16CPU/32GiB,120s native/180s container guard; tiny10s/30s.
CNF-only read-only mount, no hints/learnt imports/known roots. One call per
fixture/source, no restarts/seed/objective/option sweeps. Save native worker
launch and positive search counters, sharing, CPU/memory/terminal state.
UNKNOWN/OOM/guard not exclusion; actual16cores not a recovery claim.

Independent audit all5280 roots, exact base-circuit identity, each added
clause (including outside-window negatives), known and returned physical
states, all CNF clauses, input/key/CNF/image/code hashes, actual container
guards/state and87 reserve. Source/data exposed; diagnostic reuse, not
blind historical evaluation or a statistical null. All1036 sole actual
corpus cells loaded/hash checked, never fit or replaced by fixtures. Raw
coords0-based/header-inclusive/half-open; benchmark87/29 split explicit.
Register outcome append-only with a verified full-ledger backup before
mutation; never rewrite the historical CSV through DictReader/DictWriter.
