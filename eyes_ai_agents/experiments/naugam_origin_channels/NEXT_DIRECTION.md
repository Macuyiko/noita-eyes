# UNEXECUTED lead: root-origin carrier channel, not another pairwise sweep

No implementation/search/compatibility claim here. N878's basin proof may
permit a direct root-to-head propagation shortcut. This is separate from
N879 and must not change that frozen model/evaluation after its outcome.

For a panel target at t BEFORE its first internal CT repeat, let T be its
prior emitted labels. Let seen[q] mean the initial root card at q belongs
to T. In the stationary partner graph F(q)=q+D, an unseen target card c
can be at x=h-t*S only if the first root slot outside T encountered by
following F from x contains c.

For nonzero D on prime83 (and prime29 controls), the following necessary
carrier recurrence has a unique solution whenever T is not the full deck:

    next_unseen[q] = root[q]             if not seen[q]
    next_unseen[q] = next_unseen[q+D]    if seen[q]
    head[t,h] => next_unseen[h-t*S] == CT[t]

All arithmetic modulo p. seen can be linked to the existing root matrix
P[card,q] via OR over card in T. One bit-vector carrier per slot could link
early heads directly to root labels across many state updates, stronger
propagation than comparing two target heads. Preserve all physical clauses.
These are necessary basin-membership channels, NOT exact card locations.

Important edge cases: D0 needs a separate exact root-position treatment;
for composite p/nonunit D, a component could be entirely seen, making the
cyclic recurrence unanchored. Do NOT apply an arbitrary fixed-point choice
or allow it to exclude valid keys. Restrict or prove the correct sentinel
semantics. Empty T just repeats root readout. Target must be absent from T,
prefix must be individually nonrepeating; stop at the first repeat.

Before any fitting: inventory related origin/linked-circle encodings, freeze
plan/model/falsifier/budgets; truth-table recurrence/anchor cases, compare
complete tiny feasible-key sets, independent literal basin memberships,
known full valuation certificate, and same planted recovery criterion.
No source-mask fixing or head hints; no unchanged longer N879 retry.
