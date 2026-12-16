# N709: exact recurrence improves one recovery; gate remains incomplete

The smaller last-occurrence encoding found a compatible partition on planted
source708000 in38.0201seconds, where N708's array encoding timed out after180s.
The same second source708001 timed out UNKNOWN after180seconds. Both must pass
the frozen recovery gate, so no actual Eyes fit was attempted. This is not a
cipher exclusion, nor recovery of a genuine recipe key or plaintext.

Paired source data, native seed708,16workers,180second phase budget and no hints
were unchanged. Only the position-history encoding changed. On source0 the new
model had5209variables13320constraints versus N708's8228/22922. Search began
1.52s; native37.9032s,295437reportedbranches62579conflicts. Its one candidate
also passed exact C3 orientation, so no cut/refit occurred. On source1 the model
had5301variables13545constraints, search1.50s, native180.4583s,
1103868branches16160conflicts. Both reached genuine search. Timing is one paired
comparison, not a general speed theorem for nondeterministic16worker CP-SAT.

The recurrence is exact for the rank-only condition: after card c is output at
s, the next normal move places it in that move's selected position. It stays
there until its next output t. Hence rank(t) equals the next-normal rank after
c's most recent previous output. A new card's carrier is its label in the
anchored initial state. A tracked head forbids spurious immediate card repeats
and self-referential rank equations. Auxiliary inputs preserve state. See
PLAN.md and rank_model.py. This replaces arrays without changing N708's scope.

Calibration PASS:39288anchored exhaustive physical cases bind the same full
receipt as N708,0bcd43c8c82678d4355f003fccabe79f60bae902ee6b5eeaed8b8514d9c5a955;
64native fixed-chart cases33compatible31infeasible;12tiny exhaustive
partition/orientation cases3360partitions;114688entryguard cases. Independent
audit replays all physical source histories and shared selectors, every fitted
card/face map and entry condition, and exact selected positions for source0's
new candidate using actual physical deck swaps. Complete C3 key hash below is
a necessary-model witness, not a complete physical key. Driver219.049seconds.

Scope remains all83symbols27triples+2individually fixed auxiliary outputs,
four hypothetical trimmed C3 relative-word maps, full-body pivot taboo and
physical entry transport, plus exact E2 selected-position equalities. Missing:
face-offset history consistency, cross-panel physical key construction and
meaning. Actual unchanged full1036 corpus loaded/hashed but not fitted. No
holdout, crib, established language or factual plaintext equality. Coordinates
raw0based/header-inclusive/half-open body[1:L). Exact input/code/model/log hashes
and run traces retained in result.json; independent audit PASS.

- Corpus SHA256:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Result SHA256:6a2153e1b2f2d67d2ccedae46a11b187dac5029d73b0243ac365af9c33b3d4c6
- Auditor SHA256:bb62ed47b3924d246859a26698d326e863b115892c81f270b5c8fa0e546e7f3f
- Source0 C3 witness SHA256:2fe1acb8face44feae501997a403e8c314b30ffb429b18d7844edb3da9bc0372

A substantive next encoding can channel both directions: a repeated selected
position emits the head card left there at the previous selection of that
position. The current forward recurrence only exposes previous card emission
directly. Adding the inverse recurrence may propagate the imposed rank
equalities back to card classes more effectively. Validate that equivalence
before another fit; do not treat the known-positive timeout as family failure.
