# N24 — constraint recovery for a deterministic-increment autokey subfamily

## Model, distinction and objective

The cached Analytical Overview's ordinary ciphertext-autokey construction uses
one fixed alphabet position per plaintext character. N23 allowed82homophonic
increments, and its calibrated parallel-tempering search failed. Preserve that
result: N24 is a narrower deterministic-increment family and a new structural
constraint method, not a retuned ladder, successful reinterpretation of N23,
or proof that the broader family is excluded.

For a panel, previous raw label starts at0, and all first symbols are included:

    q(c_i) = q(c_(i-1)) + s(plaintext_i) mod83

q is an arbitrary permutation of0..82. s is an INJECTIVE assignment of the
Lplaintext characters to nonzero increments1..82. No homophonic carrier choices,
header exceptions, plaintext alignments or per-panel key. q(0)=0 fixes rotation;
do not fix q(1) in the constraint solver, allowing spectral hints in their
natural scale. Canonical comparisons subsequently normalize q(1) to1. Nonzero
increments guarantee no adjacent doubles. At most Ldistinct increments can
occur in any prefix; this is a cardinality bound, NOT N22's movement-distance
bound. A coordinate difference can be as large as82.

This is a classical hypothesis, not an authenticated developer construction.
A bounded source-only lookup preceding N24 found biography/game-design material,
not a cipher algorithm; card-magic interests supply no operation/key assumption.

The full goal still requires a complete mechanism/key, meaningful full-corpus
plaintext and independently distinguishing evidence. A structural q alone is
not a solution. Stage1 below tests recovery of q BEFORE any language/key fit.

## Stage1 exact constraint formulation and fixed heuristic

Load ALL1036canonical symbols from data/corpus.json, sole analysis corpus,
unchanged. Coordinates zero-based, header-inclusive, half-open. Fit only each
panel's first floor(2*n/3)positions (688total), including reset0->first edges.
No suffix values or supplied plaintext enter model selection/constraints.

For every distinct prefix directed edge a->b, integer q_a in[0:83), allDifferent,
q_0=0, Boolean wrap, and integer difference d_ab in[1:83) satisfy

    d_ab = q_b - q_a + 83*wrap_ab

Boolean use_d for1..82; each observed d_ab indexes a true use bit;
sum(use_d)<=L. Add redundant allDifferent on differences for outgoing edges
sharing a and incoming edges sharing b. Minimize sum(use_d), an explicit
minimum-active-alphabet objective, not language score. A returned witness is
compatibility only; UNKNOWN/timeouts are not exclusions. A SAT key may differ
from the actual planted key. Never select another key using suffix performance.

One predeclared spectral hint only: form prefix weighted transition matrix
with0.5smoothing, row-normalize, compute eigenvectors, choose the complex
eigenvector with positive imaginary eigenvalue and greatest absolute eigenvalue
(ties lowest returned index). Rank its phases, break ties by raw label, rotate
coordinates so q(0)=0. If none exists, use one seed-random permutation with
q(0)=0. Hint only, not a hard constraint; solver may abandon it. No search over
other eigenvectors, hint selection, seeds or model variants after evaluation.

OR-Tools CP-SAT: one worker, fixed seed, max120wallseconds AND30deterministic
seconds per fit, default search otherwise. Same limits for every admitted
target/control fit. Record solver/version/parameters/model-proto hash, wall/
deterministic time, conflicts/branches, incumbent/bound/status, selected q and
the actual used increment support. No claim of optimality unless OPTIMAL.

## Calibration, falsifier, split and admission

Preflight all4unchanged N06English/Finnish space/letter resources BEFORE fitting.
Two new1036character passages per mode, offsets1500/7500 within reserved70–80%
band. Earlier resources were exposed; modes can share words and are not
independent sources. No unavailable-text replacement or truncation.

Fresh plant per case: random q=[0]+permutation(1..82), one random distinct
nonzero increment for EVERY alphabet character, independent reset per panel.
Encrypt all1036characters; no carrier retries exist. If the fixed deterministic
walk does not visit all83raw labels, explicitly UNKNOWN_COVERAGE/no fit or
replacement, because exact full q recovery cannot then be claimed. Plaintext/
increments/true q are never supplied to the solver; validate the known key
against the exact prefix constraints before each fit.

Both plants per mode must return a valid key, recover q EXACTLY up to affine
gauge on ALL83labels, and put>=90%frozen suffix differences in the FROZEN
observed prefix support. This support check is not a plaintext prediction;
new suffix-only characters may be unsupported. Require independent audit of
all gates. Every other result is capability UNKNOWN, not a cipher/language
exclusion. Record true prefix-support size versus fitted minimum as a frozen,
no-refit identifiability diagnostic; do not supply the oracle to search.

Stage2 only after successful independently verified structural recovery:
separately calibrate the required injective increment->character translation
before Noita fitting. No target/control fit is authorized by Stage1 alone.
If structural gates fail, stop N24 without inventing translation variants.
If eligible, reuse16N18conditional panelwise controls preserving every known
motif/copy value and exact labeled panel/split histograms, with matched search/
selection budgets. Global raw renamings fixing reset0 are invariances, not
informative nulls. Complete coherent meaning and distinguishing predictions
remain necessary; a sparse graph embedding or objective alone is not plaintext.

## Capability checks, verification and stop

Before target fitting:64tiny graphs at n5, support caps1..4, complete oracle
over all24q with q0=0 must agree with exact CP-SAT optimum/INFEASIBLE. Known
positive and self-loop negative cases, reset/forward/inverse/gauge mechanics
and all8source/key preflights. Unknown tiny result fails capability, not excluded.

Independent checker imports no solver/optimizer: physical cyclic-wheel replay,
source/plant regeneration, literal permutation/modular/support checks, gauge
comparison, prefix-only hint/model input hashes and frozen suffix checks.
Independently verify any full-size INFEASIBLE against the known planted witness
(such a result is a defect, NEVER a real-cipher exclusion). Tiny optimality is
checked exhaustively. No full-size exclusion is claimed in this capability run.

Seed2026102723; modes add10000*index, plant adds100+i, solver adds200+i.
Maximum8structural fits, no restarts. Original results remain unchanged after
evaluation. Record all input/key/code/model/source hashes and coordinate
conventions, ledger and python -B verify.py. Hard/slow research is not an
overall goal blocker; these are scoped recovery gates, not replacement goals.

Implementation dependency preflight (before fitting): OR-Tools9.15.6755.
Record its text-format model-proto hash, as this version exposes a helper proto
rather than protobuf binary serialization. Solver formulation/budgets unchanged.
