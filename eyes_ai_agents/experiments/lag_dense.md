# N2239. Arbitrary sparse input slots with a single optional swap trigger

## Scope

All nine raw [1,40) prefixes in data/corpus.json, zero-based header-inclusive.
Common unknown reset. Read h, optionally exchange the contents of h and
the previous numeric input slot only when h is a single fixed trigger,
then rotate by a constant nonzero stride. Skip the first swap. Decisions
are deterministic given the input history. The guard keeps the readable
set disjoint from its one-step translate. No plaintext alignment, label
arithmetic or alphabet ordering is assumed. The data were previously seen.

Since 83 is prime, number positions by steps of the rotation starting at
the trigger. This makes the trigger 0 and stride +1. The allowed set H
contains 0 and has no cyclic neighbors. We can enlarge H to a maximal
independent set while keeping the observed inputs exactly as before.
An added slot does not force any read. The rule still guarantees no
adjacent repeats on every input.

## Search

lag_dense.py adapts N2238's recursive tracking to per-slot eligibility
variables. Allow a card to arrive directly from its last known position
or through its last displacement as the other card in a swap. In the
latter case it leaves position 0, and a read at h on step t requires the
displacement at step t-h here. Recursively check the earlier position,
the preceding input at that event. A swap displaces at most one other
card. Shared ciphertext prefixes force shared events and input slots by
inductive decoding. The conditions are necessary, so UNSAT excludes a
layout even if some satisfying assignments would be spurious.

Two additional necessary conditions are used.

* For a card seen in one panel at t and another at t+1, the histories
  must move it differently after the shared prefix and by t-2. Otherwise
  at t-1 it is hidden for the first read, thus hidden in both and
  unreachable by swaps. It would be readable in both at t and hence
  hidden in both at t+1. Require an event involving the card on at least
  one side in the available interval.
* E2[27] and W1[28] are 52. By the same reasoning 52 occupies the previous
  slot at their first different read at 25. Exactly one branch must swap
  there since the emitted cards differ. If W1 swaps, its input at 28 is 3.
  If E2 swaps, its input at 27 is 2. The other branch reads from the raw
  24 input advanced by its respective delay. H cannot contain both 2 and
  3. This conditional uses only the common body start.

The pilot used 100 maximal 40-slot masks per frame at 3000 conflicts.
Body start gave 99 exclusions, header-inclusive gave 39. The other runs
capped. The full body grid used batches of 128 and 10000 conflicts per
mask. All 9921 maximal masks of size 40 or 41 are UNSAT. The header-
inclusive pilot is not a full exclusion. The unrestricted split searches
in lag_sparse_pair.py reached 50000 conflicts with no conclusion.

## Coverage proof

Let the k cyclic distances from one allowed slot to the next be g_i,
starting at 0. Each is at least 2 and they sum to 83. Within each gap
we may add slots to obtain floor(g_i/2) new gaps of size 2 or 3. This
is the maximum because no gap can be smaller than 2. With o odd gaps
the largest completion has (83-o)/2 slots. So every layout with at most
three odd gaps is excluded. In particular every layout of size 40 or
41 is excluded, even if it is not maximal itself.

The tested maximal masks have gap sequences consisting of 2s with
either one 3 among 41 or three 3s among 40. There are exactly
41 + C(40,3) = 9921 distinct masks. For smaller k the number with o
odd gaps is C(k,o) times C(k-1+(83-2k-o)/2,k-1), by distributing pairs
of excess steps after choosing which gaps are odd. At k=37 the bound
covers 74391460 out of 886163135 normalized masks. These counts do not
measure posterior probability or count distinct physical keys.

## Reproduction and limits

Run lag_dense_run.py then lag_dense_verify.py with uv run --no-project
--with python-sat python -B from the repository root. The audit checks
the gap pattern, cardinality, uniqueness, solver outcomes and counts,
then verifies 13 generated common-root controls pinned to known input
slots with the same fork timing, including both possible triggering
branches. These are implementation checks, not blind recovery. Inputs
and output digests appear in lag_dense_verify.json. No claim is made
about multiple triggers, noncyclic base permutations, or unrestricted
header starts.
The initial unsplit lag_sparse.py pilot was stopped after about 450 seconds without a result. It supplies no exclusions.
