# Coupled passive-partner flow: small recovery gate before full-size LP

Model: same reversible Naugam emit/swap/right-rotate cipher. A shared
ciphertext-prefix node has occupancy x[v,card,slot]. Root occupancies are
doubly stochastic. At edge output c, head probability h_i=x[v,c,i], with
h_i=0 outside read window. For each other card a, z[a,i] is joint mass
of head i and a occupying its passive partner i+D. Require
sum_a z[a,i]=h_i and z[a,i]<=x[v,a,i+D]. Card a loses z[a,i]
from slot i+D and gains it at i, followed by rotation; observed c moves
from i to i+D. Keep row and column occupancy sums=1 at every state.
Also require z[a,i]<=h_i (redundant under the sum, omitted).

This LP couples all cards to ONE head distribution per edge, unlike N845's
separate path minima. Every physical execution is feasible. An integral
root forces all later states/heads integral and reproduces the physical
codec; fractional feasibility alone is not a key or cipher witness.

Recovery gate: first two fresh 7-card controls p7/D3/rightS1/K3,
seeds846000/846001, each three independent 24-symbol panels with a common
random initial key and direct random heads. Fit the first18 cells of each
panel (54 total), freeze any recovered integral root, predict the remaining
18 cells using source heads. Exhaust all7! root keys on training to measure
identifiability. These are benchmarks, never the analysis corpus.
The full1036 actual corpus must be loaded and hashed, but no target fit occurs
until a full83-card recovery gate is justified and separately frozen.

Unknown fitting: LP feasibility with zero objective, then16 root-only random
linear objectives, fixed seed846100+case; no source truth/hints, repeats,
rounding, integer solver, cuts, or post-hoc objectives. Stop at first integral
root and check literal physical replay. Each LP call has a10-second native
budget,120 seconds total per case; external300-second guard. Tiny LP calls
need not use16 workers. Report reached solver phase/resources where exposed.

Controls: produce one corrupted-training negative per source, preserving
lengths and no adjacent equal ciphertext symbols; lexicographic cell/value
scan, choose first corruption for which exhaustive7! replay finds no key.
Run the identical17 objectives/budget/selection on it. Not a statistical null
and no solver ranking/p-value. Record the selection cost. An LP accepting this
negative proves the relaxation is insufficient for exact compatibility.

Independent audit: literal array swap/rotation brute force and source/reserve
replay; sparse LP equations checked from exported primal solutions with a
separate stationary-frame physical interpreter for known truth. Tiny exact
enumeration of all root keys checks integral LP returned keys. LP tolerances
must be explicit; fractional certificates are numerical, not exact UNSAT.
No cipher exclusion from LP failure, numerical status, or nonrecovery.

Source data freshly generated but benchmark rule/topology/parameters and
all actual Eyes data exposed. If either unknown positive fails to return
an integral physically valid root, stop before the83-card LP: no unchanged
larger or longer attempt. Record hashes and limitations in the ledger.
