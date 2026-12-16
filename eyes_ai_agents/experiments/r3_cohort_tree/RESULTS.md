# Joint R3 trigger trees through the full Eyes corpus

**Every tested stride and landing slot admits a full joint history** when
each trigger may choose a fresh deck, provided that it places the emitted
card at one common slot outside the read window. This holds across all nine
panels with one common starting deck. It also holds for every parameter pair
previously admitted by the separate checks under the two proposed shared
opening histories.

| Scope | Width | Parameters admitted by separate checks | Full joint schedules found | Unknown |
|---|---:|---:|---:|---:|
| No opening ties | 27 | 1,736 | 1,736 | 0 |
| No opening ties | 37 | 506 | 506 | 0 |
| Both proposed opening ties | 27 | 1,449 | 1,449 | 0 |
| Both proposed opening ties | 37 | 506 | 506 | 0 |

The unconstrained rows cover every structurally no-double stride and every
outside landing at their respective widths. The tied rows impose equal
trigger flags on E1/W1 at raw [1:50) and E4/E5 at raw [1:44). The baseline
for those rows is N1161's per-panel and per-pair projections. Their previous
conditional exclusions still stand. Joint completion adds zero new exclusions.

Panels using the same deck share a cohort. If a panel's next symbol is in
the set read now by its cohort, that panel must trigger now. A normal rotation
moves every card in the read window outside it. Thus two such panels with
different current symbols cannot share that state. Within a surviving cohort,
one label can trigger, taking all the panels that read it into a new frame.
The other panels keep the accumulated slot constraints on the old frame.
The search independently matches slots for each frame and enforces the
same landing throughout. It certifies positive outcomes by saving complete
trees, whose landings can be checked without searching other schedules.

The [independent audit](audit.json) constructed matching decks and physically
replayed 241 complete target schedules, or 247,507 body-cell reads. It
recomputed their supported landings using an independently constructed
alternating graph. Four previously exposed physical controls retained their
true landings. A miniature oracle enumerated literal deck resets across 48
instances, including 33 impossible cases, and matched the search with the
echo rule enabled and disabled. The target results and input and code hashes
are pinned in `result.json` and `tied.json`.

The many independent reset decks make this relaxation too permissive to
identify the stride or landing from the full corpus. A single reusable
trigger permutation remains the constraint that could distinguish them.
The witnesses have no language or plaintext interpretation. All 1,036
symbols were loaded and historically exposed. Raw zero is external in
the model. The [plain plan](PLAN.md) and [tie plan](TIES_PLAN.md) give the
exact scopes. Run `run.py`, `tied.py` then `audit.py` from this directory
using `uv run --no-project python -B`.
