# Coupled swap-flow LP recovers small keys but fails one thirteen-card gate

N846: a new continuous formulation couples all cards through the same
head/passive-partner distribution at each ciphertext-prefix edge. Unlike
N845, card paths cannot independently choose how much passive mass to move
at that edge. This is a recovery-method result, not evidence that Noita uses
Naugam's mechanism. No actual Eyes fitting or83-card recovery was attempted.

## Small positive and negative controls

Two fresh7-card controls use D3/rightS1/K3 and three24-symbol panels each,
fitting their18-cell prefixes and reserving18 cells total. Exhaustive7!
enumeration gives exactly one physical training key in each case.

The zero-objective LP recovers both exact keys (about0.022/0.016 seconds),
and both frozen keys predict all18 reserved cells. Two length-preserving,
adjacent-double-free one-cell corruptions have no physical key by exhaustive
enumeration. All17 fixed objectives per negative return numerical LP
infeasible. That status alone is not an exact infeasibility certificate;
the separate complete integer-key enumerations establish the negatives.

Independent audit checks10080 root permutations (both training cases and
their negative counterparts),4 primal vectors including the source-truth
assignments, source generation and all36 reserved predictions. PASS.

## Thirteen-card ramp

Freeze two new13-card controls D5/rightS1/K6, three52-cell panels each;
fit39 cells/panel, reserve39 cells total. No resampling or source-key hints.

| Source | LP result | Returned root | Reserved prediction |
|---|---|---|---|
| 846200 | Zero objective optimal,5.45s | Exact source key | 39/39 |
| 846201 | All17 objectives optimal,71.72s total | All fractional | Not attempted |

The second case has52..85 fractional root entries across the17 solutions.
Feasible fractional occupancies are not physical decks. Its source key is
separately known feasible, so this is a recovery failure, not an exclusion.
The ramp stops as frozen; no29/83-card run or actual target fit follows.

Case0/1 models have28125/28366 continuous variables and23342/23543
equalities plus8352/8424 partner inequalities. Native HiGHS via SciPy1.16.3
returns positive iteration counts for every13-card call. This is a small
continuous-LP test, not a16-worker CP-SAT or Painless comparison; no CPU
parallelism claim is made. Native10s call caps and120s case caps do not fire.

The independent ramp audit checks all20 feasible vectors (including both
known-truth assignments), regenerates source data, checks flow conservation,
occupancy, partner capacity, transported states, recovered physical keys and
reserve predictions. PASS. Numerical residual tolerance is1e-6, followed by
exact integer-board replay for any claimed key. Audit does not independently
certify the LP objective optima; none is used as an exclusion.

## Formulation and what it suggests next

Each state has card/slot occupancy x. At output c, h_i=x[c,i] is head mass;
it vanishes outside the read window. For each other card a, z[a,i] is
joint mass of head i with a at partner i+D. Require sum_a z[a,i]=h_i,
z[a,i]<=x[a,i+D], and exact linear swap/rotation flow equations. Every
state is doubly stochastic. This relaxation contains every physical key.

If the INITIAL occupancy is a permutation, the emitted card fixes one
head, and the unique card at its partner slot fixes all z values. By
induction every later state is the exact physical cipher. Thus integrality
is required only at the root, not all transition variables. This provides
a concrete different mixed-integer formulation to test separately. No
integer search has been run here, and the LP failure is not retrospectively
renamed as success.

The all-integral small results establish correctness/usefulness on those
benchmarks, not scalability, a historical mechanism, or a Noita key. Different
13-card keys were not exhaustively enumerated. Known source truth was never
supplied to an unknown fit. All actual ciphertext and benchmark design were
previously exposed; source seeds were fresh and frozen before generation.

All1036 sole actual corpus cells were loaded and hashed but not fit. Raw
coordinates zero-based/header-inclusive/half-open; benchmarks are explicitly
separate fixtures. Hashes, every primal vector, native statuses/iterations,
source keys/inputs and predictions are in result.json/audit.json,
ramp13.json/ramp13_audit.json and the two NPZ archives.

```text
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_swap_flow/run.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_swap_flow/check.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_swap_flow/ramp13.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_swap_flow/check_ramp13.py
```

Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
