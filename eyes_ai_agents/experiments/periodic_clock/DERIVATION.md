# N62 — periodic phase coupling without plaintext alignment assumptions

Assume arbitrary bijective wheel q:raw83->Z83, a SHAREDphase table of periodp,
and a contiguous active window[0:30):

```text
(q(c_m[t]) + K[t mod p]) mod83 in [0:30).
```

This is a mechanism HYPOTHESIS. No plaintext source, word equality, language,
special first symbol or panel phase is established by making this assumption.

## Original positions and virtual rows

Split each panel's688cell aggregate training prefix into blocks of at mostp
cells starting at0,p,2p,... . A virtual row is a NAMEDconstraint block, not a
new corpus. At its local columnr, the original position is bp+r, so its clock
residue is EXACTLYr. Joining virtual rows at columnris therefore equivalent
to collecting all original (panel,t)with t mod p=r. Every original prefix cell
occurs once; the348suffix cells are not constraints. No glyph/order/header or
source position is changed.

For residue r, let V_rbe its distinct raw labels. A phase K[r]exists iff the
qpositions of V_rfit in a cyclic window of30slots: the window starts at-K[r].
Thus periodic phase tables reduce to exactly the same per-column condition as
N61, but with TIMEpositions coupled by the declared period. This is not the
same model as freeK[t], and a negative here cannot rewrite N61's UNKNOWN.

## Exact degree certificate in original coordinates

Join raw labels if they occur at the same original residue. If xneighbors c,
their qpositions must differ by at most29cyclic slots. Regardless of WHICH
residue witnesses the edge, q(c)is fixed and q(x)must lie among the58positions
within distance29excluding q(c). Therefore59DISTINCTneighbors of one cprove
impossibility for this period, allqand allphase-table entries.

Each certificate records59distinct neighbor labels plus original coordinate
pairs (panel,t),(panel',u)with raw values c,xand t mod p=u mod p. These are
source-grounded necessary constraints, not claimed equal plaintext or independent
statistical observations. The checker verifies values, ranges, residue equality,
no self-edge and distinctness directly against original prefixes.

When the degree bound passes, the unchanged N61common-neighborhood, two-anchor
projection and Hall-matching test may prove a contradiction. Its certificates
have the same quantifier boundary: a surviving relaxation matching is NOTone
globally compatible q/K. The degree early exit can avoid expensive distance
tables without changing this bound; every tiny assessment is compared against
the immutable original engine.

## Finite union of periods, not a chosen best period

The tested family is the UNIONof p1..83. Rejecting one pdoes not reject the
union. Every one of the83members must have its own complete certificate before
the aggregate status can be ALL_PERIODS_EXCLUDED. An UNKNOWNor missing period
prevents that claim. No suffix, score, convenient period or alternate root
selects which pto retain.

Periods need not be minimal: a phase table whose true period divides pis still
a valid witness for the periodpmodel. No quotienting/divisibility shortcut is
needed; all83tests run. Likewise, a survivor is only UNKNOWN, not a demonstrated
clock, because the N61test remains a necessary relaxation.

## Conditional generator corollaries

Every clock K[t]=f(t mod83)is period83, independent of f's complexity. In
particular ANYpolynomial with coefficients inZ83, evaluated on integertmod83,
satisfies f(t+83)=f(t); no bound on polynomial DEGREEis required. An exclusion
of the period83member therefore covers all such time-polynomial phase clocks
UNDERthe same q/window/common-reset/header assumptions. It does not cover every
polynomial recurrence in an evolving hidden state: those are different rules.

A deterministic autonomous PERMUTATIONclock on at most83states also follows a
cycle of lengthp<=83from its start. Any fixed phase output function on that
orbit is periodic with a period dividingp. Such a generator, coupled to this
same fixed wheel/window, lies inside the tested union. This is an inclusion
argument, NOTa claim that Noita's hidden state has that form or size.

An arbitrary83state NONpermutationmachine can have a transient before a cycle;
its output need not be periodic FROMPOSITION0. Startup delays, message-specific
initial state/phase, plaintext-driven updates, longer orbits/state sets, periods
over83and arbitrary nonperiodic keys are outside this test. No broad state-count
or whole-cipher exclusion follows. N61's arbitrary-phase family may remain
unresolved even if this entire periodic subfamily is rejected.

## Positive keys and meaning limits

Full-size positives choose a known period/table/wheel, then generate numeric
plaintext slots while avoiding a single previous raw output. For each panel's
next position at mostone of30slots would repeat the previous raw label, so
uniform choice among the remaining slots always exists. This is an explicit
synthetic conditioning rule, not meaningful prose or evidence that every
periodic cipher inherently avoids doubles.

Some periods necessarily use few raw labels (p1uses at most30). Keep every
positive, its unobserved labels and all83matching variables; never replace a
key to force canonical-like alphabet coverage. Positive true-gauge survival and
exact full periodic replay validate proof machinery, not unknown-key recovery.

Even a globally compatible wheel/table would need a separately supported
letter map, meaningful plaintext and independent distinguishing validation.
Neither the original-source certificate nor the finite union status is the
complete solving objective.
