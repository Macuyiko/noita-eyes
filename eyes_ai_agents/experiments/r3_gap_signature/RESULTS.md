# A fixed trigger rules out all archived independent-reset schedules

**None of the 241 full trigger schedules saved in N1171 can use a single
fixed trigger permutation.** This covers the archived witnesses, while the
stride and landing combinations may admit other schedules. Several different
full schedules pass the new necessary test. No fixed key was obtained.

## The constraint

Take two panels immediately after their last shared trigger history. They
have the same reference deck at that instant. Suppose the panels then wait
different numbers of ordinary rotations before their next trigger, and use
exactly the same sequence of gaps between triggers thereafter. The same
position in the reference deck, shifted by each panel's initial rotation
phase, must supply the two later trigger cards. The difference of their
reference slot numbers therefore equals the difference in those phases
modulo 83. A nonzero difference forbids the same card. Several such
equations can also force distinct cards onto one slot or contradict a cycle.

For one archived width-27, stride-28 schedule, E1 and W1 share their trigger
history through raw 24. E1 then triggers at raw 25 and W1 at raw 26. Both
schedules have consecutive triggers from there through raw 66 and 67
respectively. Both final triggers read card 25. The offset is one ordinary
rotation, or 28 slots, so those two reads cannot use the same card if the
trigger map is fixed. All positions refer to the archived schedule, with no
assertion that the corresponding Eyes cells are actual triggers.

| Stored schedules | With no opening ties | With both proposed opening ties |
|---|---:|---:|
| N1171 independent resets rejected by the new test | 106/106 | 135/135 |
| New schedules from the initial-phase search that pass the new test | 13/13 | 14/14 |
| New schedules from relative root equations and independent completion that pass | 26/98 | 5/130 |
| Parameters covered by the latter passing schedules | 222 | 69 |

The initial-phase rule alone accepts all the N1171 schedules because each
has the same first trigger position in every panel. The decisive change is
restarting the comparison at later shared histories. The table counts
witnesses or parameter pairs as labeled. Losing all saved witnesses for a
parameter does not exclude other schedules at that parameter. The unanchored
root-equation searches also hit their node caps on three of four physical
controls even with the completion shortcut, which limits the search
algorithm's recovery value. The true physical schedules pass the tests.

An independent graph traversal checked the root constraints, 65,536 tiny
flag schedules, 5,216 rollback operations, and 17,280 fixed physical small
keys. The shared-history version also replayed 69,120 slot equations on
miniature physical decks and 170 on four full physical controls. The
[root audit](audit.json) and [anchored results](anchored.json) pin the source,
receipts, and concrete contradictions. All target data were previously
exposed and all 1,036 symbols were loaded. Raw zero is external in the model.

Run `run.py`, `run.py --shortcut`, `run.py --relations`, `audit.py` and
`anchored.py` under `uv run --no-project python -B` from this directory. The
[initial plan](PLAN.md), [shortcut plan](SHORTCUT_PLAN.md), [equation plan](RELATIONS_PLAN.md)
and [anchored plan](ANCHOR_PLAN.md) describe the scopes.
