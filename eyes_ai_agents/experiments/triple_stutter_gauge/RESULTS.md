# N725: nine representative stutter actions in the projected geometry

**Exact finite gauge reduction, not nine keys or nine plaintexts.**

N723's two permitted relative card cycle types have924 placements/orientations
(168 three-cycles,756 four-cycles). Relabel cards by H=S3xS6, preserving the
initial blank triple012. Complete closure gives nine conjugacy orbits.

| Moved cards | Root-membership necklace | Orbit size | Residual stabilizer |
| --- | --- | ---: | ---: |
|3|000|40|108|
|3|001|90|48|
|3|011|36|120|
|3|111|2|2160|
|4|0000|90|48|
|4|0001|360|12|
|4|0011 (adjacent)|180|24|
|4|0101 (opposite)|90|48|
|4|0111|36|120|

The binary necklace records which cards of the moved cycle lie in012,
up to cyclic rotation. It completely determines H-conjugacy for one
nontrivial cycle. The fixed cards may be renamed within012 and its complement.

Producer enumerates924 actions by moved supports/cycle orders and closes
under seven adjacent-transposition generators of H in0.006s. Independent
auditor enumerates all9! permutations and classifies necklaces, then explicitly
conjugates every representative under all4320 group elements. Every orbit,
member, stabilizer and coverage check passes. No key, codebook or text is fitted;
N723's previously exposed deduction is the sole target-dependent input.

This gauge applies to the N721 **geometry projection**, which later enumerates
all4320 common initial head frames. It cannot be imposed as a residual gauge
on a full physical history whose initial head is already fixed to identity.
Fixing a representative also requires REPLACING the previous full-column
ordering by only constraints invariant under its residual centralizer. Imposing
both arbitrary gauges could exclude valid configurations. No such solver has
been run here. Substantial chart/key freedom remains in all nine cases.

All924 actions, nine representatives and exact hashes are stored in result.json.
Result SHA256 `af766a9175cdd79aa4aa0452a05f896b7cb281aaa7ad2cf350d513bce0b65305`;
auditor SHA256 `d2c0b364a04b68b24862c753250a71c1c4e7d541c5ba8f1afa9d835e6a56fbd9`.
Run `uv run --no-project python -B experiments/triple_stutter_gauge/run.py`
and the adjacent `audit.py`. No new actual-data evaluation split, native search,
statistical confidence or historical claim. This narrows how to parameterize
the next geometry search; N724's frozen result is unchanged.
