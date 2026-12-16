# The N603 toy fit does not identify predictive behavior

Both retained assignments satisfy the original synthetic constraints, but
neither those constraints nor the successful blind fit establish recovery
of the generating wheel or a complete reversible cipher. This corrects
the phrase "recovered a blind planted key" in ALIAS_RESULTS.md.

The fixture has four rows of21 symbols, of which only the16 aligned
destinations per row (64 readouts) constrain wheel coordinates. Including
the fixed anchor66, these constrain35 distinct labels. The other48 labels
may be arbitrarily permuted among their assigned coordinates. Hence each
retained assignment belongs to a set of48! distinct wheel assignments
with exactly the same fitted phases, centers, offsets and readouts. This
counts a specific ambiguity, not the full solution space and not48!
behaviorally inequivalent encoders.

There is explicit predictive divergence, rather than only numerical key
difference. Starting at phase zero, operation0 emits47 with the supplied
generating key and53 with the blind key. Swapping labels47 and2 in the
generating wheel preserves all fitted equations but changes that output
to2. For the blind wheel, swapping82 and2 changes the phase-zero output
of operation1 from82 to2, again preserving all fitted equations. Operation
IDs here are the16 aligned group identities, not established plaintext
letters. Their fitted phase increments and centers are retained unchanged
within each transposition counterexample.

The16 operations also have same-phase readout collisions for distinct
(increment, center) pairs: five pair/phase cases for the generating key,
twelve for the blind key. Thus the fixture was not a calibration of a
decoder that identifies the next input immediately from current phase
and eye. This alone does not exclude decoding with delay or a different
choice of operation alphabet, and is not an exclusion of the family.

## Checks and decision

capability.py reconstructs seed60371, exactly matches the stored generating
wheel/phases, replays all64 fitted readouts, and checks reachable phases
over the16 operations (six phases reachable in both fits). The separate
capability_audit.py checks all2256 single transpositions of the48 free
labels across the two assignments, all four original/changed assignments,
and both explicit predictive counterexamples by direct modular equations.
No solver is run. The original alias_joint.py/json are unchanged.

All five old target outcomes remain UNKNOWN. Their meaning is unchanged:
no target exclusion or target key. Longer runs of that fitting setup are
not justified by its toy calibration. Before using it for recovery, a
replacement experiment needs an operation alphabet and decoder specified
in advance, constraints on every fitted cell, and a predictive recovery
check on fresh synthetic data. Requiring a unique generating parameter
array is not necessary when equivalent predictive keys exist; the explicit
output differences here show that equivalence was not established.

All84 calibration cells and the full1036-symbol corpus were already
exposed. Counterexample words were selected retrospectively and are not
held-out predictions. The target corpus was loaded in full for its size
and hash only. Coordinates are zero-based/header-inclusive/half-open.
Input, plan and code SHA256 values are in capability.json.

Receipt SHA256:
`c47f0b986b7ee67937167f10850446fcfe4b7d4412e9adc7d27d02d900d4893d`.
Independent checker SHA256:
`779adfd36afba5ab3608724d9989c1a3fc82510e1af1e992dd6f2dcb0043ecb6`.
