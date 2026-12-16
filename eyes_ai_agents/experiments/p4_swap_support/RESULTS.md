# N405. Forced swap support under P4

The partial slot maps for the common-reset, single-destination
P4 model never force a second disjoint transposition for a
symbol by slot coexistence alone. Of 139 groups, 138 expose one
forced moved pair and one exposes none in this screen. The
model itself requires one read-to-hidden swap for every symbol.

The independent checker reconstructs all moved-pair witnesses.
A planted three-swap map passes the detection test. The observed
bound is weaker than a two-swap feasibility test. In particular,
it misses the previously proved one-swap obstruction from card
histories. A larger bound needs joint movement constraints,
rather than counting distinct symbolic slot names as physical
slots. Full 1036 exposed cells, raw zero external.
