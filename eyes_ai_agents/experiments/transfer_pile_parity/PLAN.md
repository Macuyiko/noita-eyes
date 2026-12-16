# N656: card transfer between two ordered piles

Model:83 uniquely labelled cards in two variable-length ordered piles. Input
(b,r) selects rank r in pile b, emits that card and inserts it at the front
of pile1-b. Reverse a known input by taking the front of pile1-b and reinserting
at rank r of pile b. Operations require the selected rank to exist. This is a
partial reversible rule, not a total permutation on every possible pile split.
Initial label-to-pile membership is shared across panels; within-pile orders
may differ. No alphabet/rank cap, language, numeric labelling or pile-size
assumption is imposed on the target. Additional unobserved transfers are absent.

Test only the three corrected long-word hypotheses (offsets1 onward):
E2[39:71)~E2[74:106), E4[57:90)~E5[58:91),
E4[68:102)~W4[71:105). These are plaintext assumptions. Raw coordinates are
zero-based, header-inclusive, half-open. Separately test retained output starts
0,1,2, with an arbitrary shared initial partition at each chosen start.

Let x[c] be card c's initial pile. Before raw t its current pile is x[c]
XOR parity(number of earlier retained occurrences of c). Equal inputs must
select the same pile. Hence every aligned output pair supplies an XOR equation
on two initial membership bits. An inconsistent cycle is an exact necessary
contradiction independent of ranks, orders, initial pile lengths or alphabet.
Consistency is only a necessary witness, not a full cipher key or plaintext.

Falsifier: an explicit signed cycle with XOR1 in this equation graph excludes
the exact conditional shared-membership model. No numerical/native solver or
timeout. Budget is all96 equations and83 vertices per framing, plus leave-one-
hypothesis-out cases to report which assumptions are needed. No controls or
fits are selected according to target outcome.

Controls: exhaust all3-step valid traces for all ordered two-pile splits on
3 and4 cards; verify membership parity, repeated-card rank formula and reverse
recovery. Eight fixed fresh seeds656000..656007 per framing use the full9 target lengths,
one shuffled83-card initial two-pile split41/42 and16 operations (both piles,
ranks1..8), copied via equivalence classes at the same three words after
converting raw positions to the retained-stream coordinates. For starts1/2,
the omitted raw prefix is external and an arbitrary common partition is
initialized at the retained start. No source
resampling: invalid source generation stops target admission. All sources must
pass the full equations on their true initial partition for their own framing.
The target's shared-reset assumption at each start is separate. Repeated words
and no adjacent doubles in the retained output are checked.

All target data are historically exposed. This is an exact invariant test, not
key recovery or statistical discovery; no predictive split or significance.
Freeze plan/implementation before target evaluation. Independently rebuild
counts/equations and cycle certificates without importing producer. Record all
corpus, source, input, initial-key, plan and code hashes and add scoped ledger.
