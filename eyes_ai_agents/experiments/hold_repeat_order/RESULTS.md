# Shared-input short-return constraints do not exclude the hold-array candidates

All14 previously open hold-array size/framing cases remain unresolved
under both corrected input-word policies. The strict-order graph has no
cycle, and the full nonwrapping difference constraints have explicit
integer feasible vectors. These are necessary-relaxation vectors, not
working decks, decoded input strings or cipher witnesses.

## Newly coupled input condition

The exact local rule remains N323/N324's: m holds, L=83-m active cells;
input p emits A[p], swaps it with H[p], then rotates the active row left1.
When an eye emitted at u next occurs at t, it must first have been released
from H[p_u] by a later input p_u at some u<s<t. Its active position then
decreases by1 per step, so p_t=p_u-(t-s)modL.

For gap g=t-u<=L-m+1, the active read window prevents wraparound. Therefore
1<=p_u-p_t<=g-1. For xyx (g=2), the intervening input must equal p_u,
and the third input is p_u-1 for the actual odd83-card cases. These are
shared-input constraints absent from the independent-card choices of N324.
They do not require a common initial deck.

Inputs were merged only by the three corrected trimmed long-window
hypotheses and these xyx equalities; the trimmed stutter was tested
separately. No Caboose, numeric header key or language assumption. The
28 cases are h0/m37..41 and h1/m33..41 under each of two policies.

## Outcome and exact limits

Between5 and187 nonwrapping strict edges are present per case. Longest
strict paths are only1..4 edges, far below their33..41 available indices.
No rank-range or strict-cycle contradiction follows. After this outcome,
BOUNDS_PLAN.md registers the stronger full difference-bound check. All28
systems have verified integer vectors in0..m-1 satisfying every lower and
upper difference bound. Their models and receipts remain separate.

The missing first-release coupling is important: a satisfying vector here
need not actually release a held card, choose the first later reuse of its
input, avoid earlier re-emission, or admit one common initial permutation.
Neither a recovered key nor a reason to extend the old N139 DFS budget
is supplied. More iterations of the finished graph/bound checks add nothing.
Any stronger inference needs these missing hold transitions and fresh
physical recovery calibration, not just more inequality assignments.

## Checks and hashes

925 short physical input words over arrays of size3..6 check the modular
return law and nonwrapping bounds directly. The first tiny preflight
incorrectly asserted the83-card nonwrapping xyx decrement also on even
toy arrays with m=L. Those can wrap0 to L-1. initial.py preserves that
version; the toy assertion was corrected before target evaluation, with
the actual83-card model and graph rule unchanged (FAILURES.md).

Fourteen fresh full-size physical sources, one per size/framing, use target
lengths and all four corrected copied input words. Their true input indices
satisfy every derived equality and strict inequality. The graph retains all
fourteen source assignments. Exact source/input/key hashes are in result.json.
These source checks are invariant/necessity checks, not unknown-key recovery.

audit.py imports no producer. It rebuilds every target equality graph and
short-return edge from the full corpus, verifies each integer vector against
the original bounds, and independently computes the longest strict paths.
It does not independently regenerate the full-size positive source traces.
All target data/windows previously exposed. Sole corpus data/corpus.json,
all1036 cells loaded; h1 explicitly models1027 payload cells. Raw coordinates
zero-based/header-inclusive/half-open, local time=raw-h. No heldout prediction,
native solver, language fit or statistical significance.

Receipt hashes:

- Graph result.json:
  `521750242b5f7734433e67cd756c5cd047fbaf14c4958e3dd18cfe800da2d084`.
- Difference bounds.json:
  `54546e1bf05609d47c2afe3ebd3c044a77db2e68412bf647a64cf695ce304dae`.
- Independent audit.py:
  `8bb41432ae2c892d8ac517b16654e48eec013cda51ae549bc9baa562b7d3636f`.

N139's failed recovery and N323/N324's surviving necessary projections
remain unchanged. This establishes a valid extra input relation and its
present insufficiency, not support for the hold-array mechanism.
