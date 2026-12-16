# Capacity from first appearances

All nine panels start at the same phase of an 83-card circle. An input reads
its fixed index on the circle. An arbitrary permutation of previously emitted
labels may alter the display, separately at every read. A label that appears
for the first time is necessarily unchanged. We allow all input subsets and
do not assume that ciphertext numbering has any geometric meaning.

For any nonzero constant stride, renumber positions so the stride is one.
With a periodic five-step schedule whose five strides sum to a nonzero value,
rescale so that sum is five modulo 83. Absorb the common phase into the deck.
A first appearance of x at raw t forces an input at

    rank[x] - t - q[t mod 5]    (mod 83), q[0] = 0.

A zero sum would give identical circles at W1[34] and E2[39]. Their proposed
equal inputs and different fresh outputs 26 and 16 exclude that case.
This covers rotations only. General position permutations need another test.

Equal inputs with fresh outputs fix relative ranks. For each connected group
of constrained labels, choose one origin and compute each forced rank and
each required input as a linear form in q. Placing the group translates its
rank and input sets by the same amount. Ranks of different groups must be
disjoint. Their required input sets may overlap freely. For any one q we fix
one group by global rotation and enumerate possible translations of the others.

## Constant rotation

Three repeat-supported hypotheses suffice to exclude at most 37 inputs in
both conventions. W1[40] and E2[45] use the same input. W1[40] and W1[70]
use the same input. W1[70] and E2[80] use the same input. All four outputs
are fresh in their respective panels. Thus if eye 47 starts at rank zero,
eyes 6, 68 and 41 have ranks 5, 30 and 40. The remaining labels have free
ranks. Even that relaxation fails when the required slots for every first
appearance across the nine panels are included.

For the 60 repeat-supported ties, only nine direct ties have fresh outputs
at both ends. The least capacity satisfying the resulting first-appearance
conditions is 44 including headers and 43 skipping headers. At those caps
the saved ranks fail four and five equality groups involving previously
seen outputs, respectively. They do not prove a full fit at either cap.

## Period-five rotation

Using the 153 proposed equalities from N2130, with W1[64] vs W1[94] omitted,
the 12 groups with most distinct input forms alone exclude at most 50 inputs
including headers and at most 52 skipping headers. Every one of 83^4 phase
vectors was considered. The next caps have passes in the projection only.
The weaker 60-tie question at general period five is open.

## Reproduction

Build fresh_inputs.c, fresh_slots.c and fresh_positions.c using zig cc -O3
-march=native -shared to freshinputs.dll, freshslots.dll and freshpositions.dll
in TEMP. Run the Python scripts fresh_inputs_scan, fresh_inputs_caps,
fresh_inputs_deep, fresh_positions, fresh_inputs_phase and fresh_inputs_audit
with uv run --no-project python -B in experiments paths from the repository root.
The native fixed-clock search returns 0 for an exhausted failure, 1 for a pass,
and -1 at the node cap. No capped case is used for an exclusion. The audit
checks direct set enumeration on small circles, prefix-preserving global
renamings, 24 planted assignments and an independent 37-input Python subset
check under the weak policy. All coordinates are raw zero based header inclusive.
All observations were exposed before the tests.
