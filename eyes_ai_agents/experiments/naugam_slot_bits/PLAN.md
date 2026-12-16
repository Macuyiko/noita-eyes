# Direct slot-value mux circuit and Painless29-card recovery gate

Inspected N668 slot-array SMT and N826 binary card-position CNF. This circuit
uses explicit fixed-slot CARD-ID bits and conditional swaps, not SMT arrays,
modular position arithmetic or the N850 occupancy matrix. Ledger inventory
found no exact slot-value mux-network entry; this is not an exhaustive claim
about every historical implementation. Same unsolved Naugam model.

Root deck: p slots, w=ceil(log2 p) ID bits each, values0..p-1 and pairwise
distinct. At each known CT edge c choose one of K one-hot head selectors.
H_i implies ORIGINAL parent slot i has ID c. Sequentially conditionally
swap slots i and i+D for all i; exactly one selector is true. Both outputs
of each swap use its SAME pre-swap pair. Then right-rotate slot REFERENCES
by S. All identities are retained in bits; no per-state AllDifferent needed
because swaps preserve root bijection. This encodes the exact physical cipher.
No PT word ties, language, resync, root-order assumptions or source hints.

Before unknown fitting: exhaustive local mux/XOR truth tables (including
wrong output rejection), head-AMO checks, complete p5 and p7 root-permutation
comparisons against literal physical replay using incremental tiny SAT
assumptions. Include impossible adjacent-double cases. Evaluate known physical
roots/heads through the complete gate DAG and check EVERY CNF clause and
every stored deck state independently, not just final output. Stop on any
disagreement. Tiny gate max180 seconds, no subset silently called exhaustive.

Recovery controls: immutable exposed N848/N849 sources848000/848001,
p29/D12/rightS2/K14,261 training/87 reserved each. Freeze encoder/solver
before source evaluation; first SAT key physically replayed and frozen
before exact-key/head/reserve comparison. Both controls must pass before
any separately frozen83-card run. Stop after first failure. No retries,
resampling, alternative key selection after seeing reserve, or hyperparameter
sweep. Known truth valuations are checked separately, never given to solver.

Use existing immutable N825 Painless image
sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06,
binary SHA256 a2dc2176ea91ab1c24558081de6a80154bed75bcb1509743c4f845c62442175f.
16 Kissat workers/default diversification/HordeSat local sharing, -c=16
-solver=k -shr-strat=1 -gshr-strat=-1 -v=1 -t=120; Docker16CPU/32GiB,
180s external container guard. Native tiny SAT/UNSAT preflights10s/30s guard.
Read-only input mount; no known-key pins or imported clauses. Save native
worker/phase/counter/sharing and container resource/terminal evidence; do not
infer16 active workers from options. UNKNOWN/OOM/guard not exclusion.

Independent audit: literal physical root enumeration, every known/returned
CNF clause, encoded state/inputs vs independent deck replay, exact source,
input/key/code/CNF/image hashes, actual memory/CPU/terminal status,87 reserved
predictions. Smaller CNF alone is not recovery (N826). Exposed controls are
diagnostic reuse, not blind historical prediction or a statistical null.
All1036 sole actual corpus cells loaded/hash checked, not fit or substituted.
Raw coords0-based/header-inclusive/half-open; benchmark87/29 split explicit.
No actual/83-card fit under this plan. Register outcome and verify baseline.
