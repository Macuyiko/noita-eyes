# N678: exhaustive fixed-axis intersections for non-shear displacement lines

Same conditional AGL(2,9) grid81 plus separate2 extras and four corrected
trimmed input/read-head word hypotheses as N674/677. All1036 corpus cells
loaded, all data previously exposed. Raw zero-based/header-inclusive/half-open,
window offsets1..L-1 only. No key/history/plaintext/language fit.

New finite-plane existence condition: in order4/8 normal form
g(x,y)=(x+b*y,a*y), a!=1. Displacement direction(b,a-1) is not parallel to
the fixed axis. Each observed displacement line therefore intersects the
complete9-point axis in exactly one of its labeled points. Earlier closure
tested equality/inequality but did not select these finite intersections.

For all84 surviving N674 axis/extra cases, enumerate all9x9 choices for the
axis intersections of the two observed displacement trajectories. Add the
first point to trajectory seed1, second to trajectory seed2; keep their
direction equality. They may coincide: do NOT require distinct intersections.
Same-point parallel lines must merge. Axis/trajectory distinction follows from
the full axis and a known nonfixed point; a parallel-axis merge would exceed9.
Run frozen N626 closure capped20000 proof records per branch. Same geometry
test covers both orders4/8; no double counting as independent evidence.

6804 branches,600 wallseconds total checked between branches. >9-point line
is a branch certificate. Caps/unstarted UNKNOWN, not exclusions. An axis case
is excluded for non-shear orders only if all81 choices are certified negative.
Combine with N677 shear cases only after independently checking referenced
proof/gate hashes. Surviving closures/intersection choices are not embeddings.
Store proofs as gzip JSONL to keep bounded-memory auditing possible.

Controls first: exact arithmetic check all62 admissible normal-form matrices
and72 off-axis points each: axis intersections absent for shear, unique for
orders4/8. Reuse8 exposed N674 known-coordinate fixtures;4 non-shear true
intersection pairs run the same closure cap and must preserve known geometry;
4 shear fixtures verify why this existence rule does not apply. These are
soundness fixtures, not statistical nulls or blind recovery. Independent audit
rebuilds corpus maps/cases/complete product partition, checks every seed,
replays proofs and terminal conditions, verifies source geometry and aggregate
whole-case/typed-family deductions. Record hashes, ledger, baseline verifier.
