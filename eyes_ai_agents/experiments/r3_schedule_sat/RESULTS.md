# Nonchronological trigger search on full physical controls

The segment solver found complete relaxed schedules on every attempt.
**All sixteen failed the fixed-permutation check.** Both controls supplied
their true width, stride and landing, with schedules and keys hidden. The
planned calibration gate stayed closed, so the master was never run on
either real Eyes setting.

| Control | Segment edges | Minimum triggers in every selected schedule | Triggers in the generating schedule | True trigger positions matched | Raw rejection cutoffs |
|---|---:|---:|---:|---:|---|
| Width 27, stride 29 | 27,462 | 27 | 41 | 6–9 | 25–26 |
| Width 37, stride 37 | 29,039 | 21 | 35 | 4–6 | 36–114 |

The CP-SAT master uses one path of legal ordinary segments per panel, one
landing slot, and a common root constrained by the first segments. Equal
histories impose the same-state label and adjacent-echo rules. The master
also includes the applicable orbit and paired-return exclusions. It reached
active search in all sixteen attempts after 4.59–5.75 seconds. Native times
were 10.13–12.71 seconds per attempt at 16 workers. Each solution minimized
the number of triggers in its current relaxation. That preference favored
sparse schedules which missed most generating trigger positions. The minima
are lower bounds for the physical model at the respective fixture parameters.

## Reusable shared-state contradictions

The [independent core check](cores.json) established that thirteen of the
sixteen cuts hold for all outside-window landings. The shortest needs seven
raw columns of two synthetic panels and a shared deck at their start. In
that candidate, E1 reads card 45 at head zero at raw 19. W4 rotates normally
for six steps and must read the same card at raw 25. It is now at
`(0 - 6*29) % 83 = 75`, outside the 27-slot window. This conclusion holds
for any entry arrangement or trigger map. The two raw positions belong to
the width-27 control fixture.

The [longer echo check](carry.json) generalizes this to any lag. It compares
the source head domain in one panel with the shifted head domain required
by a repeated label in a second panel, conditional on shared history at
the source and ordinary rotations in that second panel. It detects all
eight width-27 master candidates and none of the width-37 candidates. The
true controls pass. This yields 15,581 and 12,760 conditional mode clauses
on the exposed Eyes at the two selected settings. The original eight-round
master did not use them, and no real stride, landing slot or cipher is
excluded by the census.

Adding the longer echo clauses to the master raised the width-27 minimum
from 27 to 28 triggers. The selected candidate reached raw 79 before the
fixed-map check failed, whereas all eight previous candidates failed at
raw 25 or 26. Both the objective and the returned solution differ, so this
single rerun measures one repaired failure mode. At width 37 the minimum
remained 21, and the selected candidate failed at raw 38. Both new cuts
were checked independently. See the [rerun receipt](carry_master.json).

## Exact synthesis with supplied flags

The [known-flags test](known_flags.json) used both generating trigger
schedules, the true landings, and only the root and map domains obtained by
transport propagation. Neither exact solve returned a key within the
60-second native budget. Both went beyond presolve, starting search at
28.41 and 27.04 seconds and reporting 112,896 and 116,494 branches. The
solver reported `UNKNOWN` in both cases. The supplied physical keys remain
valid witnesses. This separates a second bottleneck, synthesizing the key
permutations even after the flags are supplied.

## Verification and scope

The [solver audit](audit.json) rebuilt the per-panel matchings and common
initial chart for every master witness, confirmed that all sixteen searches
entered conflict search and independently reproduced the sixteen learned
exclusions. The miniature comparison tried 25,920 literal keys and made
sixteen exact/master solver checks. The longer echo check also verifies
head transport on 17,280 miniature physical keys. All 1,036 target cells
were loaded and have been historically exposed. Raw zero is external.

Run `main.py`, `audit.py`, `cores.py`, `carry.py`, `known_flags.py` and
`carry_master.py` from
this directory with `uv run --no-project --with ortools==9.15.6755 python -B`.
The [master plan](PLAN.md), [core plan](CORE_PLAN.md), [carry plan](CARRY_PLAN.md)
the [known-flags plan](KNOWN_FLAGS_PLAN.md) and [rerun plan](CARRY_MASTER_PLAN.md)
define the scopes. JSON receipts
pin the relevant code, input and log hashes. The historical key and
plaintext remain open.
